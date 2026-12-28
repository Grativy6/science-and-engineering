"""Rebuild the typed request, explicit negatives, state lower bound and reachability controls."""
from echo_build import HERE,SHIFT,CORE,prepare,execute,save,need,sha
from pathlib import Path
from collections import Counter
from itertools import combinations
import re,tempfile,sys,json
SOURCES=CORE[:4]+[HERE/"roles.sv"]
READ="read_verilog -sv "+" ".join(f.name for f in SOURCES)
NAMES=["exact","merge","quote","blanket","ignore","person","approve","live","uncertain"]
def solve(d,out,key,kind,fault,index,proof):
    script=f"""{READ} role_proof.sv
chparam -set TEST {kind} -set FAULT {fault} -set ROUTE {index} role_proof
hierarchy -top role_proof
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trial.aig"""
    execute(d,"yosys","-Q","-T","-p",script)
    action="pdr -T 32" if proof else "bmc3 -F 39 -T 20"
    cmd=f"read_aiger trial.aig; print_stats; {action}; print_status"
    log=re.sub(r'\x1b\[[0-9;]*m','',execute(d,"./usr/bin/berkeley-abc","-c",cmd))
    (out/(key+".txt")).write_text(log)
    frame=None
    if proof:need("Property proved" in log and "Status = 1" in log,(key,log[-660:]))
    else:
        m=re.search(r"asserted in frame (\d+)",log)
        need(m and "Status = 0" in log,(key,log[-660:]))
        frame=int(m[1])
    print(key,frame if frame else "proved",flush=True)
    return dict(test=kind,fault=fault,route=index,script=script,engine=cmd,sha=sha(d/"trial.aig"),frame=frame)
def cost(d,style):
    code=f"""{READ}
chparam -set STYLE {style} roles
synth -top roles -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
clean; stat -liberty cells.lib
write_json mapped.json"""
    log=execute(d,"yosys","-Q","-T","-p",code)
    cells=json.loads((d/"mapped.json").read_bytes())["modules"]["roles"]["cells"]
    parts=Counter(x["type"] for x in cells.values())
    need(not any(t.startswith("$") for t in parts),"unmapped")
    return dict(cells=sum(parts.values()),ff=sum(v for k,v in parts.items() if k.startswith("DFF")),
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1]))
def sim(d,out,i):
    execute(d,"iverilog","-g2012","-s","role_test",f"-Prole_test.FAULT={i}","-o","test",*[p.name for p in SOURCES],"role_test.sv")
    log=execute(d,"vvp","test")
    (out/f"sim-{i}.txt").write_text(log)
    need(f"PASS {i} " in log,i)
    results=[dict(frames=[]) for _ in range(26)]
    for l in log.splitlines():
        if l.startswith("sample "):
            v,n,k,*r=map(int,l.split()[1:])
            a=results[n]['frames']
            need(v==i and k==len(a) and len(r)==19,"shape")
            a.append(r)
        if l.startswith("out "):
            v,n,ask,w,e=map(int,l.split()[1:])
            x=results[n];frames=x["frames"]
            need(v==i and len(frames)==7 and frames[3][10]==ask and frames[4][11]==w and frames[6][14]==e,"summary")
            x.update(offer=ask,writes=w,effect=e)
    if i==0:
        need("proposals 2048 positive 6" in log and "timed 4608 positive 3072" in log and "quotations 72" in log and "controls 60" in log,"sweeps")
        rows=[[None]*13 for _ in range(14)]
        for l in log.splitlines():
            if l.startswith("suffix "):
                r,k,p=map(int,l.split()[1:]);need(rows[r][k] is None,"duplicate")
                rows[r][k]=p
        need(all(v is not None for row in rows for v in row),"continuations")
        signature=[[int(bool(v)) for v in row] for row in rows]
        need(len({tuple(a) for a in signature})==14,"alias")
        dist={f"{u}-{v}":next(k for k in range(13) if signature[u][k]!=signature[v][k]) for u,v in combinations(range(14),2)}
        save(out/"distinguish.json",dict(output=rows,signature=signature,differences=dist))
    return results
def run(out):
    out.mkdir()
    files=SOURCES+[HERE/name for name in ("role_test.sv","role_sequences.svh","role_proof.sv")]
    with tempfile.TemporaryDirectory(prefix="who-acts-") as wd:
        d=Path(wd);prepare(d,files)
        cases={name:sim(d,out,i) for i,name in enumerate(NAMES)}
        save(out/"frames.json",cases)
        for key,at,want,wrong in [("merge",1,0,1),("quote",4,0,2),("blanket",0,4,0),
             ("ignore",16,0,2),("person",10,0,32),("approve",9,0,2),("live",22,4,8),("uncertain",20,0,2)]:
            need(cases["exact"][at]["effect"]==want and cases[key][at]["effect"]==wrong,key)
        print("PASS 26 scenarios, 9 designs, 182 suffixes",flush=True)
        meta=dict(sources={f.name:sha(f) for f in files},abc=sha(d/"usr/bin/berkeley-abc"),library=sha(d/"cells.lib"),formal={})
        for name,t,fault,k,want in [("monitor",0,0,0,True),("paired",1,0,0,True)]+[
                (f"reachable-{i}",2,0,i,False) for i in range(6)]+[(NAMES[i],3,i,0,False) for i in range(1,9)]:
            meta["formal"][name]=solve(d,out,name,t,fault,k,want)
        meta["map"]=[cost(d,i) for i in range(2)]
        print(meta["map"])
        save(out/"record.json",meta)
if __name__=="__main__":run(Path(sys.argv[1]).resolve())
