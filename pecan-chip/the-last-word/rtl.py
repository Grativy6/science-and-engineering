"""Run with Icarus Verilog, vvp and Yosys. No hardware access."""
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
src=Path(__file__).resolve().parent

def run(*command):
    r=sp.run(command,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=90)
    if r.returncode: raise RuntimeError(r.stdout[-1050:])
    return r.stdout

with TemporaryDirectory(prefix="owner-transfer-") as td:
    tmp=Path(td)
    for f in [src/"dock_owner.sv",src/"bench.sv",src.parent/"save-my-seat/seat_reader.sv"]:
        (tmp/f.name).write_bytes(f.read_bytes())
    print(run("iverilog","-V").splitlines()[0],run("yosys","-V").strip(),flush=True)
    for test in ("plan_tb","dock_tb"):
        run("iverilog","-g2012","-Wall","-s",test,"-o","sim","seat_reader.sv","dock_owner.sv","bench.sv")
        print(run("vvp","sim").splitlines()[0],flush=True)
    run("yosys","-Q","-p","read_verilog -sv seat_reader.sv dock_owner.sv; synth -top dock_owner -flatten -noabc; check -assert; write_json net.json")
    import json
    cells=json.loads((tmp/"net.json").read_text())["modules"]["dock_owner"]["cells"]
    print(len(cells),"generic logic cells including",sum("DFF" in c["type"] for c in cells.values()),"temporary flip-flops")
