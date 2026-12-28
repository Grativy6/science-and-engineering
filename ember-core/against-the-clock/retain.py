"""Retain source identifiers, small STA reports and mapping evidence, not large scratch products."""
from pathlib import Path
import sys,hashlib,gzip,re,shutil,json
from timing import require
from prepare import digest
CASES=["raw","sweep","guard","margin","bracket_slow","bracket_fast","margin_pins"]

def bundle(root,out,b,r):
    d=root/f"{b}x{r}-plain"
    dest=out/f"{b}x{r}"
    dest.mkdir(parents=True,exist_ok=False)
    for name in CASES:
        for ext in ('.rpt','.json','.tcl'):
            shutil.copyfile(d/(name+ext),dest/(name+ext))
    for name in ("tree.json","pad.json","margin_change.json","logic.json","src/init.ys","direct.ys","src/load.constr"):
        shutil.copyfile(d/name,dest/Path(name).name)
    identity={}
    for name in ("coarse.il","coarse.json","direct.v","tuned.v","buffered.v","margin.v"):
        p=d/name
        identity[name]=dict(bytes=p.stat().st_size,sha256=digest(p))
    for name in ("init.log","direct.log"):
        with (d/name).open('rb') as f, gzip.open(dest/(name+".gz"),'wb',compresslevel=7) as g:
            shutil.copyfileobj(f,g)
    report=(d/"margin.rpt").read_text()
    mapped=(d/"margin.v").read_text()
    # Identify the two endpoints of every measured phase and flag constant
    # endpoints separately. These names come from the actual mapped FF pins.
    cells={}
    for m in re.finditer(r"(?m)^  (DFF\S+) (\w+) \(\n((?:    \..+\n)+)  \);",mapped):
        cells[m[2]]=dict(re.findall(r"\.(\w+)\(([^)]+)\)",m[3]))
    result=json.loads((d/"margin.json").read_bytes())
    ends={}
    for p in result["paths"]+[result["min"]]:
        for end in (p["start"],p["end"]):
            base=end.split('/')[0]
            if base in cells:ends[base]=cells[base]["Q"].strip()
            else:ends[base]=base
    part=report.split("BEGIN CHECK")[1].split("END CHECK")[0].strip()
    flags=part.splitlines()
    require(len(flags)==3 and "2 unconstrained endpoints" in flags[0],part[:300])
    pin,=re.findall(r"(?m)^\s+(\w+)/D$",part)
    require("section[3]" in part and "assign section[3] = 1'b0;" in mapped and
            cells[pin]["D"]=="1'b1" and "primed" in cells[pin]["Q"],"live unconstrained endpoint")
    direct=(d/"direct.log").read_text()
    marks=re.findall(r"Chip area for module .*?:\s*([0-9.]+)",direct)
    require(len(marks)==1 and "0 problems" in direct,"synthesis checks")
    identity.update(endpoints=ends,constant_endpoints={"section[3]":0,pin+"/D":1},
                    flops=len(cells),direct_area=float(marks[0]),cells=int(re.search(r"(?m)^CELLS (\d+)",report)[1]))
    with (dest/"netlist.json").open("x") as f:json.dump(identity,f,indent=1)
    print("Retained",b,r,len(cells),flush=True)
if __name__=="__main__":
    for bits in (32,33):
        for phases in (2,4):bundle(Path(sys.argv[1]),Path(sys.argv[2]),bits,phases)
