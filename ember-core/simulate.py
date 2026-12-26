"""Clock the public ROM through the complete processor and two PECAN docks."""
import json,shutil,subprocess as sp,sys,tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SOURCES=[
    'math_unit.sv','ember_core.sv','first-layer/row_math.sv',
    'whole-model/whole_ember.sv','whole-model/piece_picker.sv',
    '../pecan-chip/save-my-seat/seat_reader.sv','../pecan-chip/the-last-word/dock_owner.sv',
    'may-i-ask/ask_port.sv','may-i-ask/paired.sv','may-i-ask/bridge.cpp','whole-model/demo.cpp']

LAYER=['math_unit.sv','ember_core.sv','first-layer/row_math.sv',
       'first-layer/first_layer.sv','first-layer/native.cpp','first-layer/probe.cpp']

def execute(top,sources):
    with tempfile.TemporaryDirectory(prefix="ember-public-") as work:
        root=Path(work)
        for p in sources:
            shutil.copyfile(ROOT/p,root/Path(p).name)
        shutil.copyfile(ROOT/"whole-model/rom.hpp",root/"rom.hpp")
        cmd=["verilator","--cc","--exe","--build","-j","2","--top-module",top,
             "-Wno-fatal","-Wno-WIDTH","-CFLAGS","-O3 -std=c++17 -fno-fast-math -ffp-contract=off",
             *[Path(p).name for p in sources]]
        run=sp.run(cmd,cwd=root,stderr=sp.STDOUT,stdout=sp.PIPE,text=True,timeout=300)
        if run.returncode:raise RuntimeError(run.stdout[-2500:])
        exe=root/"obj_dir"/("V"+top)
        sim=sp.run([exe],cwd=root,text=True,stdout=sp.PIPE,timeout=900,check=True)
        return sim.stdout

def clock():
    print(execute("first_layer",LAYER),end="",flush=True)
    return [json.loads(row) for row in execute("paired",SOURCES).splitlines()]

if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Supply a fresh output path")
    out=Path(sys.argv[1])
    if out.exists():raise SystemExit("Use a new path")
    data=clock()
    with out.open("x",encoding="utf-8") as output:json.dump(data,output,indent=2)
    for row in data:print(row["input"],row["fused"],row["cycles"],row["tokens"],row["bus"][4])
