"""Compare one identical delayed request after a pause, a trusted end or reset."""
from turncheck import COMMON,require,HERE
import json,shutil,sys,subprocess as sp,tempfile
from pathlib import Path

with tempfile.TemporaryDirectory(prefix="end-marker-") as td:
    tmp=Path(td)
    files=COMMON+["gap_tb.sv"]
    for f in files:shutil.copyfile(HERE/f,tmp/Path(f).name)
    sp.run(["iverilog","-g2012","-s","gap_tb","-o","test",*[Path(x).name for x in files]],
           cwd=tmp,check=True,timeout=40)
    logs=sp.check_output(["vvp","test"],cwd=tmp,text=True,timeout=120).splitlines()
    rows=[list(map(int,line.split()[1:])) for line in logs if line.startswith("GAP ")]
    require(rows==[[2**i,m,int(m==0)] for i in range(17) for m in range(3)],"gap outcomes")
    require("PASS gap" in logs,"early return")
    print("PASS 51 trials, 17 delays, 17 displays in powered pauses, none after end or reset")
    if len(sys.argv)>1:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(rows,f)
