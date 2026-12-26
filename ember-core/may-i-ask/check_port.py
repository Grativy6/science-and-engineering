"""Clocked frame and permission checks with Icarus and Yosys on PATH."""
from pathlib import Path
import json,shutil,subprocess as sp,sys,tempfile
HERE=Path(__file__).resolve().parent
ENG=HERE.parents[1]
SRC=[ENG/"pecan-chip/save-my-seat/seat_reader.sv",ENG/"pecan-chip/the-last-word/dock_owner.sv",
     HERE/"ask_port.sv",HERE/"properties.sv"]

def assemble(tmp):
    for p in SRC:shutil.copyfile(p,tmp/p.name)


def run(tmp,*args):
    r=sp.run(args,cwd=tmp,timeout=105,text=True,stdout=sp.PIPE,stderr=sp.STDOUT)
    if r.returncode:raise RuntimeError(r.stdout[-2400:])
    return r.stdout

def solver(tmp):
    checks=[]
    seq=" -seq 28 -set-at 1 reset_n 0"
    for top,cmd,expected in [
            ("allowance_check","-verify -prove bad 0","SUCCESS!"),
            ("time_check","-verify -prove bad 0"+seq,"SUCCESS!"),
            ("time_check","-falsify -prove show 0"+seq,"model found: FAIL!")]:
        script=("read_verilog -sv "+" ".join(p.name for p in SRC)+
                f"; prep -top {top} -flatten; memory_map; async2sync; opt; check -assert; sat {cmd}")
        raw=run(tmp,"yosys","-Q","-p",script)
        if expected not in raw:raise RuntimeError(raw[-850:])
        print("PASS",top,cmd,flush=True)
        checks.append({"top":top,"query":cmd,"result":"witness exists" if "falsify" in cmd else "no violation"})
    return checks

def exercise(tmp):
    shutil.copyfile(HERE/"cases.sv",tmp/"cases.sv")
    run(tmp,"iverilog","-g2012","-s","port_tb","-o","port_sim",*[p.name for p in SRC[:3]],"cases.sv")
    output=run(tmp,"vvp","port_sim")
    rows=[l for l in output.splitlines() if l.startswith("PASS ")]
    if len(rows)!=1:raise RuntimeError(output[-600:])
    print(rows[0],flush=True)
    return json.loads(rows[0][5:])

if __name__=="__main__":
    if len(sys.argv) not in (2,3):raise SystemExit("choose sat, bench or all and optional new JSON path")
    with tempfile.TemporaryDirectory(prefix="ember-rules-") as td:
        tmp=Path(td)
        assemble(tmp)
        print(run(tmp,"yosys","-V").strip(),run(tmp,"iverilog","-V").splitlines()[0])
        results={}
        if sys.argv[1] in ("sat","all"):results["sat"]=solver(tmp)
        if sys.argv[1] in ("bench","all"):results["fixture"]=exercise(tmp)
        if not results:raise ValueError("choose sat, bench or all")
        if len(sys.argv)==3:
            with open(sys.argv[2],"x",encoding="utf-8") as f:json.dump(results,f,indent=2)
