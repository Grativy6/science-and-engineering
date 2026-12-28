"""Reproduce matched lamp histories and exact first disagreement bounds."""
from echo_build import CORE,HERE,execute,need,save,sha,sources,SHIFT
import itertools,json,tempfile,shutil,sys
from pathlib import Path

FIELDS="main_ok replace part_valid part finish command feature approve owner_live bound ready action wr wdata word blink event resident draft".split()
def load(p):return json.loads(p.read_bytes())
def row(mode,trial,old):return f"{mode}.{trial}.{old}"
def timelines(d):
    episodes={};suffixes={};frames=0
    for m in range(10):
        execute(d,"iverilog","-g2012","-s","echo_trace",f"-Pecho_trace.MODE={m}","-o","trace",*sources().split(),"echo_trace.sv")
        text=execute(d,"vvp","trace")
        for l in text.splitlines():
            if l.startswith("sample "):
                mode,t,h,j,*data=map(int,l.split()[1:])
                lane=episodes.setdefault(row(mode,t,h),dict(trace=[]))
                need(m==mode and j==len(lane["trace"]) and len(data)==len(FIELDS),l)
                lane["trace"].append(data);frames+=1
            elif l.startswith("outcome "):
                mode,t,h,starts,spent,end=map(int,l.split()[1:])
                lane=episodes[row(mode,t,h)];rows=lane["trace"]
                need(end==len(rows)-1 and rows[-1][15]==starts and sum(r[12] for r in rows)==spent,l)
                lane.update(starts=starts,spent=spent)
            elif l.startswith("suffix "):
                prefix,k,starts,spent=map(int,l.split()[1:])
                need(starts==spent and starts==(prefix+k>=3),l)
                suffixes.setdefault(prefix,[]).append(starts)
    need(len(episodes)==200 and sorted(map(tuple,suffixes.values()))==[(0,0,0),(0,0,1),(0,1,1),(1,1,1)],"coverage")
    for m,t,h in itertools.product(range(10),range(10),range(2)):
        a=episodes[row(m,t,h)];got=a["starts"];spent=a["spent"]
        expect=h and ((t==0 and m in (0,1,5)) or (t==1 and m in (0,2)) or
            (t==2 and m in (0,1)) or (t==3 and m<=5) or t in (4,9) or (t==8 and m==9))
        need(got==int(expect) and spent==int(expect or (h and t in (5,7))),(m,t,h,got,spent))
        base={4:3,7:6,8:6}.get(m)
        if base:need(a==episodes[row(base,t,h)],("whole trace",m,t,h))
        if h and t<3:
            b=episodes[row(m,t,0)]
            edge=max(k for k,v in enumerate(a["trace"]) if v[1])
            need([r[:9] for r in a["trace"][edge:]]==[r[:9] for r in b["trace"][edge:]],"different fresh inputs")
            if m in (3,4,6,7,8):
                need(a["trace"][edge:]==b["trace"][edge:],"old history leaked")
    return dict(fields=FIELDS,frames=frames,suffixes=suffixes,episodes=episodes)

def confirm(d,records,out,result):
    # Frames are zero-based. A Yosys run of length f excludes a violation
    # on frames 0 through f-1. The Icarus trajectory exhibits it at f.
    report=load(records/"proof.json")
    for key,m,t,base in [("shared",5,0,3),("changed_scope",3,3,6),("no_neutral",9,8,8)]:
        f=report[key]["frame"]
        a=result["episodes"][row(m,t,1)]["trace"];b=result["episodes"][row(base,t,1)]["trace"]
        need(len(a)==len(b)==f+1 and a[-1][15]==1 and b[-1][15]==0,key)
        script=f"""read_verilog -sv {sources()} echo_pair.sv
chparam -set LEFT {base} -set RIGHT {m} -set USE 1 echo_pair
prep -top echo_pair -flatten
async2sync; opt; check -assert
sat -seq {f} -timeout 28 -verify -prove violation 0"""
        log=execute(d,"yosys","-Q","-T","-p",script)
        need("no model found: SUCCESS!" in log,key)
        (out/f"{key}-prefix.txt").write_text(script+"\n"+log[log.index("Solving problem with"):])
        print(key,"first difference",f,flush=True)
def main(out,records):
    out.mkdir()
    files=CORE+[HERE/"echo_trace.sv",HERE/"echo_pair.sv"]
    pins=load(records/"sources.json")["files"]
    with tempfile.TemporaryDirectory(prefix="echo-traces-") as temp:
        d=Path(temp)
        for p in files:
            if p.name in pins:need(sha(p)==pins[p.name],p.name)
            shutil.copyfile(p,d/p.name)
        result=timelines(d)
        result["source"]=sha(HERE/"echo_trace.sv")
        with (out/"episodes.json").open("x") as stream:json.dump(result,stream,separators=(",",":"))
        print("PASS 200 compiled sequences",result["frames"],"sampled frames",flush=True)
        confirm(d,records,out,result)
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
