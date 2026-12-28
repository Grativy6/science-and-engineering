"""Bounded local runs, cached tools. Keep the first six recorded RTL transcripts immutable."""
from pathlib import Path
import hashlib,json,subprocess as sp,tempfile,shutil,re,sys,itertools,os
from collections import Counter
HERE=Path(__file__).resolve().parent
SHIFT=Path(__import__("os").environ["PECAN_DATA"])/"lab"
CACHE=Path(__import__("os").environ.get("PECAN_TOOLS","."))
ABC="647287c7cfe518af90dbfea71316484aa0ca7cdac130450a1a17b9030a118e58"
LIB="8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1"
CORE=[HERE.parent/"save-my-seat/seat_reader.sv",HERE.parent/"still-ember/ember_port.sv",HERE.parent/"still-ember/still_ember.sv",HERE/"interlock.sv",HERE/"echo.sv",HERE/"queue_port.sv"]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,key):
    if not v:raise ValueError(key)
def save(p,value):
    with p.open("x",encoding="utf8",newline="\n") as f:json.dump(value,f,indent=2);f.write("\n")
def execute(d,*args,timeout=50):
    s=sp.run(args,cwd=d,capture_output=True,text=True,timeout=timeout,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    need(not s.returncode,(args[0],s.stdout[-800:],s.stderr[-800:]))
    return s.stdout+s.stderr
def prepare(d,files):
    for p in files:shutil.copyfile(p,d/p.name)
    need(sha(CACHE/"logic.deb")==ABC and sha(CACHE/"cells.lib")==LIB,"tool pins")
    execute(d,"dpkg-deb","-x",CACHE/"logic.deb",d)
    shutil.copyfile(CACHE/"cells.lib",d/"cells.lib")
def sources():return " ".join(p.name for p in CORE)
def clocked(d,out):
    records={}
    for mode in range(6):
        execute(d,"iverilog","-g2012","-s","echo_test","-Pecho_test.MODE="+str(mode),"-o","sim",*sources().split(),"echo_test.sv")
        response=execute(d,"vvp","sim")
        original=SHIFT/"echo-01"/f"cases-{mode}.txt"
        need(original.read_text()==response,(mode,"trial changed"))
        actual=[list(map(int,l.split()[1:])) for l in response.splitlines() if l.startswith("case ")]
        need(len(actual)==56 and len(set(tuple(x[1:5]) for x in actual))==56,"trials")
        for m,t,old,cold,h,proposal,spent,lamp,word,draft in actual:
            need(m==mode and draft==(113 if h else 42),"draft")
            need(word==5121+spent and lamp<=spent<=proposal,"authority")
            need(proposal==(t>=3 or (old and not cold and m in [(0,1),(0,2),(0,1,5)][t])),"prediction")
            need(spent==(proposal and t!=5) and lamp==(spent and t not in (4,6)),"decision")
        records[mode]=dict(rows=len(actual),sha=sha(original),leaks=sum(x[7] for x in actual if x[1]<3))
    save(out/"prior.json",records)
    print("PASS 336 earlier cases",flush=True)
def formal(d,out,name,left,right,use,prove):
    # One sample forces reset. AIGER takes a single synchronous step for
    # every subsequent rising edge. Undefined values remain nondeterministic.
    script=f"""read_verilog -sv {sources()} echo_pair.sv
chparam -set LEFT {left} -set RIGHT {right} -set USE {use} echo_pair
hierarchy -top echo_pair
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trial.aig"""
    execute(d,"yosys","-Q","-T","-p",script)
    abc="pdr -T 25" if prove else "bmc3 -F 65 -T 20"
    cmd=f"read_aiger trial.aig; print_stats; {abc}; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",cmd)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{name}.txt").write_text(log)
    need(not re.search(r"unknown command|[Ee]rror:|Cannot open",log),log[-850:])
    frame=None
    if prove:
        need("Property proved" in log and "Status = 1" in log,(name,log[-650:]))
    else:
        m=re.search(r"asserted in frame (\d+)",log)
        need(m and "Status = 0" in log,(name,log[-650:]))
        frame=int(m[1])
    print(name,"proved" if prove else f"reachable frame {frame}",flush=True)
    return dict(left=left,right=right,property=use,result="proved" if prove else "witness",frame=frame,
                script=script,engine=cmd,sha=sha(d/"trial.aig"))
def cost(d,mode):
    source=f"read_verilog -sv {sources()}\n"
    top="interlock" if mode<0 else "queue_port"
    if mode>=0:source+=f"chparam -set MODE {mode} queue_port\n"
    log=execute(d,"yosys","-Q","-T","-p",source+f"""synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
clean; stat -liberty cells.lib
write_json mapped.json""")
    cells=json.loads((d/"mapped.json").read_bytes())["modules"][top]["cells"]
    parts=Counter(c["type"] for c in cells.values())
    need(not any(t.startswith("$") for t in parts),parts)
    return dict(cells=sum(parts.values()),registers=sum(n for k,n in parts.items() if k.startswith("DFF")),
                area=float(re.search(r'Chip area for module [^:]+: ([\d.]+)',log)[1]))
TESTS=[
 ("clear_valid",3,4,0,True),("shared",3,5,1,False),
 ("hold",3,0,1,False),("keep_queue",3,1,1,False),("keep_cue",3,2,1,False),
 ("reload_clear",3,3,4,True),("reload_joint",5,5,4,False),
 ("changed_scope",3,6,1,False),("latest_valid",6,7,0,True),
 ("latest_small",6,8,0,True),("no_neutral",8,9,1,False),
 ("latest_helps",8,8,3,True),("reload_small",8,8,4,True),("lamp",8,8,2,False)]
def main(out):
    out.mkdir()
    files=CORE+[HERE/"echo_test.sv",HERE/"echo_pair.sv"]
    with tempfile.TemporaryDirectory(prefix="echo-state-") as wd:
        d=Path(wd);prepare(d,files)
        ident={p.name:sha(p) for p in files}
        save(out/"sources.json",dict(files=ident,abc=sha(d/"usr/bin/berkeley-abc"),lib=LIB,
            yosys=execute(d,"yosys","-V").strip(),iverilog=execute(d,"iverilog","-V").splitlines()[0]))
        clocked(d,out)
        proof={}
        for t in TESTS:proof[t[0]]=formal(d,out,*t)
        save(out/"proof.json",proof)
        costs={}
        for mode in (-1,3,4,5,6,7,8,9):
            result=cost(d,mode)
            costs[mode]=result
            print(mode,result,flush=True)
        save(out/"cost.json",costs)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
