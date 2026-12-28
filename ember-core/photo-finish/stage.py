"""Use the unchanged two-edge synthesis recipe on the two shorter phase schedules."""
from pathlib import Path
import sys,json,subprocess as sp,shutil
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
import prepare,direct
sys.path.insert(0,str(HERE.parent/"both-ends"))
import ends

def build(root,b,rate):
    if rate not in (2,4) or b not in (32,33):raise ValueError('reader')
    d=root/f"{b}x{rate}-plain"
    d.mkdir()
    src=d/"src"
    paths=ends.sources(b,src,rate)
    model=HERE.parent/"short-circuit"/"recipes"/str(b)
    for name in ("init.ys","load.constr"):shutil.copyfile(model/name,src/name)
    expected=(src/"init.ys").read_text().splitlines()[0].split()[2:]
    if expected!=[p.name for p in paths if p.suffix==".sv"]:raise ValueError("file order")
    hashes={f.name:prepare.digest(f) for f in src.iterdir()}
    (d/"sources.json").write_text(json.dumps(hashes,indent=1))
    with (d/"init.log").open("w") as f:
        sp.run(["yosys","-Q","-s","init.ys"],cwd=src,stdout=f,stderr=sp.STDOUT,check=True,timeout=1000)
    direct.lower(root,b,rate)
if __name__=="__main__":
    root=Path(sys.argv[1])
    if sys.argv[2]=="setup":prepare.setup(root,Path(sys.argv[3]))
    else:build(root,int(sys.argv[2]),int(sys.argv[3]))
