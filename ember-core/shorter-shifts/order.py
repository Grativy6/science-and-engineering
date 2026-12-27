"""Compare a permuted pair of equal extents on every slot in the old software codec."""
from pathlib import Path
import tempfile, subprocess, sys, json
HERE=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="swap-") as d:
    program=Path(d)/"order"
    subprocess.run(["g++","-std=c++17","-O2","-I",HERE.parent/"no-catalog",HERE/"order.cpp","-o",program],
                   check=True,timeout=120)
    result=json.loads(subprocess.check_output([program],timeout=90))
    actual=json.loads(Path(sys.argv[1]).read_bytes())
    for restored, trial in zip(result,actual,strict=True):
        a,b=trial["observed"]
        if (restored["bits"]!=trial["bits"] or restored["first"]+761!=a["id"] or
            restored["past"]-1!=b["id"] or restored["last_replies"]!=[a["result"],b["result"]]):
            raise ValueError("RTL endpoints")
    print("PASS software control",result)
    if len(sys.argv)==3:
        with open(sys.argv[2],"x",encoding="utf8") as out:
            json.dump(result,out,indent=1)
