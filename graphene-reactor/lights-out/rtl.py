"""Run with Python 3, iverilog, vvp and yosys on the path."""
from pathlib import Path
import subprocess as sp, tempfile, json
base=Path(__file__).resolve().parent


def run(*args):
    r=sp.run(args,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=45)
    if r.returncode:
        raise RuntimeError(r.stdout[-1200:])
    return r.stdout



with tempfile.TemporaryDirectory(prefix="tag-power-") as temp:
    tmp=Path(temp)
    iv,vvp,ys=["iverilog"],["vvp"],["yosys"]
    print(run(*iv,"-V").splitlines()[0],run(*ys,"-V").strip())
    (tmp/"target.sv").write_bytes((base/"durable_tag.sv").read_bytes())
    (tmp/"proof.sv").write_bytes((base/"proof.sv").read_bytes())
    run(*iv,"-g2012","-Wall","-s","test_link","-o","sim","target.sv",base/"link_tb.sv")
    print(run(*vvp,"sim").splitlines()[0])
    out=run(*ys,"-Q","-p","read_verilog -sv target.sv proof.sv; hierarchy -top proof; proc; flatten; opt; sat -verify -prove bad 0")
    if "SUCCESS" not in out:raise ArithmeticError("SAT check")
    print("PASS all legal receipt_step writes: one selected address, safe publication, convergence within three writes, one for live records.")
    run(*ys,"-Q","-p","read_verilog -sv target.sv; synth -top durable_link -flatten -noabc; check -assert; write_json cells.json")
    from collections import Counter
    cells=Counter(x["type"] for x in json.loads((tmp/"cells.json").read_text())["modules"]["durable_link"]["cells"].values())
    print("Generic cells, excluding storage, detector and power supervision",dict(cells))
    print("Volatile flip-flops",sum(n for k,n in cells.items() if "DFF" in k))
