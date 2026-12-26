"""Clocked checks. Run with Icarus Verilog, vvp and Yosys on the path."""
from pathlib import Path
import sys, subprocess as sp, tempfile, json
base=Path(__file__).resolve().parent


def run(*args):
    r=sp.run(args,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=45)
    if r.returncode:
        raise RuntimeError(r.stdout[-1200:])
    return r.stdout




sys.path.insert(0,str(base))
from drift import revised
other=fixtures=base.parent/"the-handoff"
sys.path.insert(0,str(other))
import handoff
from handoff import reachable_states,begin,end
handoff.rows21=revised  # independent integer oracle, local to this process


def cases():
    ranges=list(revised())
    for w in reachable_states():
        if not w.slot:
            for idx,(lo,_) in enumerate(ranges):
                hi=ranges[idx+1][0]-1 if idx<20 else (1<<22)-1
                for i in {lo,hi}:
                    yield w.code(),0,i,begin(w,1-w.attempt,i,synced=True).code()
        else:
            yield w.code(),2,0,end(w,w.attempt).code()
            cut=ranges[w.slot-1][1]
            for j in sorted({0,(1<<23)-1,cut,max(0,cut-1)}):
                yield w.code(),1,j,end(w,w.attempt,j).code()

with tempfile.TemporaryDirectory(prefix="bank-check-") as temp:
    tmp=Path(temp)
    iv,vvp,ys=["iverilog"],["vvp"],["yosys"]
    print(run(*iv,"-V").splitlines()[0],run(*ys,"-V").strip())
    (tmp/"jobs.txt").write_text("".join(" ".join(map(str,row))+"\n" for row in cases()))
    (tmp/"target.sv").write_bytes((base/"retimed.sv").read_bytes())
    run(*iv,"-g2012","-Wall","-s","tests","-o","sim","target.sv",fixtures/"handoff_tb.sv")
    print(run(*vvp,"sim").strip())
    run(*ys,"-Q","-p","read_verilog -sv target.sv; synth -top handoff -flatten -noabc; check -assert; write_json cells.json")
    from collections import Counter
    cells=Counter(x["type"] for x in json.loads((tmp/"cells.json").read_text())["modules"]["handoff"]["cells"].values())
    print("Volatile flip-flops",sum(n for k,n in cells.items() if "DFF" in k))
    print("Generic cells",sum(cells.values()),"excluding persistent storage, receiver and capture hardware")
    source= base.parent/"lights-out"
    run(*iv,"-g2012","-Wall","-s","paired","-o","linked","target.sv",
        source/"durable_tag.sv",other/"receipt_inbox.sv",fixtures/"paired_tb.sv")
    print(run(*vvp,"linked").splitlines()[0])
