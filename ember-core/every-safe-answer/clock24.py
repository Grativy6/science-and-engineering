"""Compile a temporary shared ROM and exercise the clocked listener adapter."""
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
from catalog import Catalog,collect
from compact import HERE,require


def run(tmp,*args):
    r=sp.run(args,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=300)
    if r.returncode:raise RuntimeError(r.stdout[-1800:])
    return r.stdout


def clock(tmp):
    paths=["../three-bits-home/tray.sv","../lending-library/recipes.sv",
           "../tomorrows-peaches/neighbor.sv","../the-same-listener/listener.sv",
           "reader24.sv","reader.cpp"]
    for p in paths:shutil.copyfile(HERE/p,tmp/Path(p).name)
    logs=run(tmp,"verilator","--cc","--exe","--build","-j","1","--top-module","reader24",
            "-CFLAGS","-std=c++17","-Wno-fatal",*[Path(p).name for p in paths])
    warnings=[w for w in logs.splitlines() if w.startswith("%Warning")]
    require(all(w.startswith("%Warning-WIDTHEXPAND: recipes.sv:") for w in warnings),warnings)
    print("Library widening warnings",len(warnings),flush=True)
    c=Catalog(collect()[0])
    c.write(tmp)
    with (tmp/"expected.bin").open("xb") as f:
        for key in c.curves:
            off=(len(key)//28)*14
            f.write(key[off:off+14])
    result=json.loads(run(tmp,str(tmp/"obj_dir"/"Vreader24")))
    require(result["ranked_ids"]==c.size and result["owner_boots"]==2*c.meta["slots"],"codes")
    require(result["answers"]==7*len(c.entries) and result["moves"]==6*len(c.entries),"responses")
    require(result["handoff_cuts"]==5*len(c.entries) and result["move_cuts"]==72,"interruptions")
    print("PASS reader24",result,flush=True)
    return dict(bench=result,hashes=c.meta["hashes"])


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="safe-answer-") as wd:
        data=clock(Path(wd))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(data,f,indent=1)
