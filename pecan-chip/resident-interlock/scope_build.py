"""Recompile the integrated scope tests and check the sampled input streams."""
from echo_build import HERE,SHIFT,CORE,prepare,execute,save,need,sha
from pathlib import Path
from collections import Counter
import re,tempfile,sys,json
SOURCES=CORE[:4]+[HERE/"scoped.sv"]
READ="read_verilog -sv "+" ".join(p.name for p in SOURCES)
NAMES=["exact","split","blanket","ignore","address","redirect"]
def formal(d,out,label,test,fault,route,want):
    script=f"""{READ} scope_proof.sv
chparam -set TEST {test} -set FAULT {fault} -set ROUTE {route} scope_proof
hierarchy -top scope_proof
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trial.aig"""
    execute(d,"yosys","-Q","-T","-p",script)
    engine="pdr -T 32" if want else "bmc3 -F 45 -T 28"
    cmd=f"read_aiger trial.aig; print_stats; {engine}; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",cmd)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{label}.txt").write_text(log)
    frame=None
    if want:need("Property proved" in log and "Status = 1" in log,(label,log[-750:]))
    else:
        m=re.search(r"asserted in frame (\d+)",log)
        need(m and "Status = 0" in log,(label,log[-550:]))
        frame=int(m[1])
    print(label,"invariant" if want else f"example {frame}",flush=True)
    return dict(test=test,fault=fault,route=route,script=script,engine=cmd,sha=sha(d/"trial.aig"),frame=frame)
def estimate(d,style):
    code=f"""{READ}
chparam -set STYLE {style} scoped
synth -top scoped -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
clean; stat -liberty cells.lib
write_json mapped.json"""
    log=execute(d,"yosys","-Q","-T","-p",code)
    cells=json.loads((d/"mapped.json").read_bytes())["modules"]["scoped"]["cells"]
    parts=Counter(x["type"] for x in cells.values())
    need(not any(t.startswith("$") for t in parts),"mapping")
    return dict(cells=sum(parts.values()),ff=sum(v for k,v in parts.items() if k.startswith("DFF")),
        area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1]))
def simulate(d,out,fault):
    execute(d,"iverilog","-g2012","-s","scope_test",f"-Pscope_test.FAULT={fault}","-o","sim",*[f.name for f in SOURCES],"scope_test.sv")
    text=execute(d,"vvp","sim")
    (out/f"sim-{fault}.txt").write_text(text)
    need(f"PASS {fault} " in text,"sim incomplete")
    result=[dict(frames=[]) for _ in range(23)]
    for line in text.splitlines():
        if line.startswith("sample "):
            m,t,k,*row=map(int,line.split()[1:]);a=result[t]["frames"]
            need(fault==m and len(a)==k and len(row)==18,"frame shape")
            a.append(row)
        if line.startswith("out "):
            m,t,prop,w,e=map(int,line.split()[1:])
            r=result[t]
            need(fault==m and len(r["frames"])==6,"count")
            need(r["frames"][2][9]==prop and r["frames"][3][10]==w and r["frames"][5][13]==e,"mismatched summary")
            r.update(proposal=prop,writes=w,effects=e)
    need(all(len(x["frames"])==6 and "effects" in x for x in result),"coverage")
    if not fault:
        need("admissions 4096 positive 32" in text and "timed 768 positive 512" in text and "controls 56" in text,"main bench")
        need([(i,x["effects"]) for i,x in enumerate(result) if x["effects"]]==[(0,1),(1,2),(5,1),(18,1),(19,1),(22,1)],"exact")
    return result
def run(out):
    out.mkdir()
    files=SOURCES+[HERE/"scope_test.sv",HERE/"scope_proof.sv"]
    with tempfile.TemporaryDirectory(prefix="which-no-") as wd:
        d=Path(wd);prepare(d,files)
        results={name:simulate(d,out,i) for i,name in enumerate(NAMES)}
        save(out/"frames.json",results)
        need(results["split"][2]["effects"]==2 and results["blanket"][5]["effects"]==0 and
            results["ignore"][20]["effects"]==1 and results["address"][4]["effects"]==1 and
            results["redirect"][19]["effects"]==8,"negative controls")
        print("PASS cross product and five controls",flush=True)
        metadata=dict(sources={f.name:sha(f) for f in files},abc=sha(d/"usr/bin/berkeley-abc"),library=sha(d/"cells.lib"),formal={})
        for name,t,fault,k,want in [("monitor",0,0,0,True),("paired",1,0,0,True)]+[
            (f"reachable-{i}",2,0,i,False) for i in range(4)]+[(NAMES[i],3,i,0,False) for i in range(1,6)]:
            metadata["formal"][name]=formal(d,out,name,t,fault,k,want)
        metadata["map"]=[estimate(d,i) for i in range(2)]
        print(metadata["map"])
        save(out/"record.json",metadata)
if __name__=="__main__":run(Path(sys.argv[1]).resolve())
