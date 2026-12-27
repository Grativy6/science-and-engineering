"""Build one temporary Verilator bench for the rolling stock word."""
from pathlib import Path
import shutil
import subprocess as sp

HERE=Path(__file__).resolve().parent

def build(tmp):
    paths=["../three-bits-home/tray.sv","../lending-library/recipes.sv","neighbor.sv","bench.cpp"]
    for path in paths:
        shutil.copyfile(HERE/path,tmp/Path(path).name)
    cmd=["verilator","--cc","--exe","--build","-j","1","--top-module","neighbor",
         "-Wno-fatal","-CFLAGS","-std=c++17",*[Path(p).name for p in paths]]
    result=sp.run(cmd,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=200)
    warnings=[s for s in result.stdout.splitlines() if s.startswith("%Warning")]
    if result.returncode or not all(s.startswith("%Warning-WIDTHEXPAND: recipes.sv:") for s in warnings):
        raise RuntimeError(result.stdout[-1850:])
    print("Library widening warnings",len(warnings),flush=True)
    return tmp/"obj_dir"/"Vneighbor"
