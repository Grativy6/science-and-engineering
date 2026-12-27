"""Compare all old intervals to the new grouped arithmetic circuit at full width."""
from linker import compiled,need,json,run
from pathlib import Path
import sys,tempfile

def variants(fn,lanes=(1,8)):
    out=[]
    with tempfile.TemporaryDirectory(prefix="phase-run-") as root:
        for bits in (32,33):
            for n in lanes:out.append(fn(Path(root)/f"b{bits}n{n}",bits,n))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(out,f,indent=1)
    return out

def scan(tmp,bits,lanes):
    unit=compiled(tmp,bits,lanes,"inspect","check.cpp")
    r=json.loads(run(tmp,unit))
    need(sum(r["ticks"])+1==r["walk_done"] and sum(r["counts"])==r["blocks"],"accounting")
    need(sum(r["physical"][3:6])==r["prefix_groups"] and
         sum(r["counts"][3:6])==r["prefix_checks"] and r["largest_batch"]==420,"phase coverage")
    r["lanes"]=lanes
    print("PASS",bits,lanes,"walk",r["walk_done"],"sections",r["ticks"],"physical",r["physical"],flush=True)
    return r

if __name__=="__main__":variants(scan)
