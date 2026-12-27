"""Yosys process counts on whole readers and operation depth on the front alone."""
from compose import old, sources, CONFIGS
import structure, subprocess, re, sys, tempfile
from pathlib import Path


def measure(tmp, bits, n):
    # Reuse the earlier connectivity checks, supplying this build's source tree.
    structure.sources = old.sources if n == 8 else sources
    result = structure.check(tmp,bits,n)
    cmd = (f"read_verilog -sv prefix.sv; chparam -set BITS {bits} front; "
           "hierarchy -check -top front; proc; opt; check -assert; ltp -noff")
    out = subprocess.run(["yosys","-p",cmd],cwd=tmp/"source",stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT,check=True,text=True,timeout=90).stdout
    lengths = re.findall(r"Longest topological path in front \(length=(\d+)\)",out)
    old.need(len(lengths)==1 and "loop detected" not in out.lower(), "front path")
    result["depth"] = int(lengths[0])
    print("PASS front",bits,n,"abstract path",lengths[0],flush=True)
    return result


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="shift-cost-") as root:
        data=[measure(Path(root)/f"{b}-{n}",b,n) for b,n in CONFIGS+((32,8),(33,8))]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            old.json.dump(data,out,indent=1)
