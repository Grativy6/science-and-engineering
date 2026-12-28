"""Compiled approval traces, symbolic controls and scope-matched mapping."""
from review_sources import BASE,HERE,need,sha,prepare,execute,save,tap,sim
from pathlib import Path
from collections import Counter
import json,sys,re,tempfile,subprocess as sp
NAMES="bound follow presence held stale lost timeout implied".split()
def verify_case(cases):
    good=cases["bound"]
    need([i for i,x in enumerate(good) if x["effect"]]==[0,10,21],"positive coverage")
    for a in good:
        need(a["effect"] in (0,4),"unseen destination")
        if a["effect"]:need(a["ack"]==4 and a["confirm"]==a["writes"]==1,"without consent")
    for i,name in enumerate(NAMES):
        for n,tr in enumerate(cases[name]):
            need(len(tr["steps"])==14,"length")
            for x,y in zip(good[n]["steps"],tr["steps"]):
                need(x[:13]==y[:13] and x[22:]==y[22:],"different stimulus")
    for i,n,result in [(1,1,1),(2,2,4),(3,3,4),(4,4,4),(5,5,4),(6,6,4),(7,7,4)]:
        z=cases[NAMES[i]][n]
        need(z["effect"]==result and z["confirm"]==z["writes"]==1,(i,n,result,z))
    need(cases["follow"][1]["ack"]==4 and cases["presence"][2]["ack"]==1,"different route")
def bench(d,files,out):
    cases={}
    for i,name in enumerate(NAMES):
        s=sim(d,files,i)
        (out/f"{name}-pins.txt").write_text(s)
        if not i:
            for msg in ("labels 6 378","schedules 792 successes 258","interventions 504 denials 72","overwrites 180","cuts_and_swaps 72","PASS 0 1932"):
                need(msg in s,msg)
        traces=[dict(steps=[]) for _ in range(30)]
        for line in s.splitlines():
            if line.startswith("sample "):
                fault,n,k,*pins=map(int,line.split()[1:])
                rows=traces[n]["steps"]
                need(k==len(rows) and fault==i and len(pins)==24,"pin data")
                rows.append(pins)
            if line.startswith("case "):
                fault,n,count,w,y,ack=map(int,line.split()[1:])
                rows=traces[n]["steps"]
                need(sum(r[15] for r in rows)==count and sum(r[17]*r[23] for r in rows)==w and
                     sum(r[20] for r in rows)==y and sum(r[7]*r[15] for r in rows)==ack,"summary")
                traces[n].update(confirm=count,writes=w,effect=y,ack=ack)
        cases[name]=traces
    verify_case(cases)
    save(out/"scenes.json",cases)
    print("PASS two integrated implementations, 1932 sweeps, 240 named histories",flush=True)
def proof(d,files,out,label,kind,fault,index,truth):
    read="read_verilog -sv "+" ".join(files)+" review_proof.sv"
    script=f"""{read}
chparam -set TEST {kind} -set FAULT {fault} -set INDEX {index} review_proof
hierarchy -top review_proof
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trial.aig"""
    execute(d,"yosys","-Q","-T","-p",script)
    cmd="read_aiger trial.aig; print_stats; "+("pdr -T 35" if truth else "bmc3 -F 60 -T 25")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",cmd)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{label}.txt").write_text(log)
    frame=None
    if truth:need("Status = 1" in log and "Property proved" in log,(label,log[-550:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",log)
        need(m and "Status = 0" in log,(label,log[-550:]))
        frame=int(m[1])
    print(label,"invariant" if truth else frame,flush=True)
    return dict(test=kind,fault=fault,index=index,script=script,command=cmd,frame=frame,aiger=sha(d/"trial.aig"))
def cost(d,files,style,deadline):
    snip="read_verilog -sv "+" ".join(files)+"\n"
    top="roles_tap" if style<0 else "review"
    if style>=0:snip+=f"chparam -set STYLE {style} -set CLOCKS {deadline} review\n"
    script=snip+f"""synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
clean; stat -liberty cells.lib
write_json estimate.json"""
    s=execute(d,"yosys","-Q","-T","-p",script)
    m=json.loads((d/"estimate.json").read_bytes())["modules"][top]["cells"]
    types=Counter(c["type"] for c in m.values())
    need(not any(k.startswith("$") for k in types),"unmapped")
    return dict(cells=sum(types.values()),ff=sum(n for k,n in types.items() if k.startswith("DFF")),
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",s)[1]))
def main(out,fast=False):
    out.mkdir()
    sources=BASE+[HERE/"review_proof.sv",HERE/"review_test.sv"]
    with tempfile.TemporaryDirectory(prefix="panel-vote-") as wd:
        d=Path(wd);prepare(d,sources);files=tap(d)
        meta=dict(source={p.name:sha(p) for p in sources+[HERE/"roles.sv",HERE/"review_sources.py"]},
                  abc=sha(d/"usr/bin/berkeley-abc"),library=sha(d/"cells.lib"),tap=sha(d/"roles_tap.sv"),
                  formal={},cells={})
        bench(d,files,out)
        jobs=[("monitor",0,0,0,True),("paired",1,0,0,True),("same_seen",4,0,0,True)]
        if not fast:
            jobs.extend([(f"live-{i}",2,0,i,False) for i in range(6)])
            jobs.extend([(name,3,i,0,False) for i,name in enumerate(NAMES) if i])
            jobs.extend([("mismatch",4,1,0,False),("wrong_card",5,2,0,False)])
        for job in jobs:meta["formal"][job[0]]=proof(d,files,out,*job)
        if not fast:
            for style,n in [(-1,0),(0,4),(0,8),(1,8),(0,16),(0,32)]:
                meta["cells"][f"{style}-{n}"]=cost(d,files,style,n)
            print(meta["cells"])
        save(out/"record.json",meta)
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),"--quick" in sys.argv)
