"""Yosys self-composition of the actual pair guard, including its arithmetic."""
import json
import resource
import subprocess as sp
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def limit():
    cap=2500*1024**2
    resource.setrlimit(resource.RLIMIT_AS,(cap,cap))

def check():
    runs=[]
    for depth,signal,mode in [(8,"bad","verify"),(6,"answered","falsify"),(6,"changed","falsify")]:
        sat=f"sat -{mode} -seq {depth} -set-at 1 reset_n 0 -prove {signal} 0"
        cmd=("read_verilog -sv ../three-bits-home/tray.sv ../lending-library/recipes.sv "
             "neighbor.sv lockstep.sv; hierarchy -top lockstep; proc; flatten; opt; "
             "async2sync; opt; memory_map; opt; check -assert; "+sat)
        r=sp.run(["yosys","-p",cmd],cwd=HERE,stdout=sp.PIPE,stderr=sp.STDOUT,
                 text=True,timeout=65,preexec_fn=limit)
        token="no model found: SUCCESS" if mode=="verify" else "model found: FAIL"
        if r.returncode or token not in r.stdout:raise RuntimeError(r.stdout[-1100:])
        runs.append(dict(command=sat,signal=signal,result="proved within bound" if mode=="verify" else "reachable"))
        print("PASS",sat,flush=True)
    return runs

if __name__=="__main__":
    report=check()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(report,f,indent=1)
