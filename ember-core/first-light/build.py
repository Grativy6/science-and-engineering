"""Temporary clocked builds on one CPU. All stimuli are synthetic."""
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
HERE=Path(__file__).resolve().parent

def need(ok,why):
    if not ok:raise ArithmeticError(why)

def run(tmp,*args,timeout=540,data=None):
    done=sp.run(args,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=timeout,input=data)
    if done.returncode:raise RuntimeError(done.stdout[-1650:])
    return done.stdout

def build(tmp,bits,top,files,params=()):
    tmp.mkdir(exist_ok=True)
    for f in files:shutil.copyfile(HERE/f,tmp/Path(f).name)
    units=[Path(f).name for f in files if f.endswith((".sv",".cpp"))]
    out=run(tmp,"verilator","--cc","--exe","--build","-j","1","--top-module",top,
            "-Wno-fatal",f"-GBITS={bits}",*params,"-CFLAGS",f"-std=c++17 -fno-jump-tables -DSIZE_BITS={bits}",*units)
    warnings=[s for s in out.splitlines() if s.startswith("%Warning")]
    need(all(s.startswith("%Warning-WIDTHEXPAND: recipes.sv:") for s in warnings),warnings)
    print(top,bits,"build complete, inherited arithmetic warnings",len(warnings),flush=True)
    return str(tmp/"obj_dir"/("V"+top))

SCAN=["format.svh","envelopes.sv","walk.sv"]
EARLIER=["../no-catalog/arithmetic.hpp","../no-catalog/reader.hpp","../no-catalog/corpus.hpp"]

def compare(tmp,bits):
    exe=build(tmp,bits,"inspect",SCAN+EARLIER+["inspect.sv","scan.cpp"])
    result=json.loads(run(tmp,exe))
    need(result["walk_done"]==sum(result["ticks"])+1 and sum(result["counts"])==result["blocks"],"timing")
    print("PASS",result,flush=True)
    return result

def main(fn):
    with tempfile.TemporaryDirectory(prefix="pecan-wake-") as wd:
        data=[fn(Path(wd)/str(bits),bits) for bits in (32,33)]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:json.dump(data,out,indent=1)

if __name__=="__main__":main(compare)
