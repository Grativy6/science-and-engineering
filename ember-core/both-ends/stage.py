"""Use the unchanged two-edge synthesis recipe on the full eight-event design."""
from pathlib import Path
import sys,json,subprocess as sp,shutil
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
import prepare,direct
import ends

def build(root,b):
    d=root/f"{b}x8-plain"
    d.mkdir()
    src=d/"src"
    paths=ends.sources(b,src,8)
    model=HERE.parent/"short-circuit"/"recipes"/str(b)
    for name in ("init.ys","load.constr"):shutil.copyfile(model/name,src/name)
    expected=(src/"init.ys").read_text().splitlines()[0].split()[2:]
    if expected!=[p.name for p in paths if p.suffix==".sv"]:raise ValueError("file order")
    hashes={f.name:prepare.digest(f) for f in src.iterdir()}
    (d/"sources.json").write_text(json.dumps(hashes,indent=1))
    with (d/"init.log").open("w") as f:
        sp.run(["yosys","-Q","-s","init.ys"],cwd=src,stdout=f,stderr=sp.STDOUT,check=True,timeout=1000)
    direct.lower(root,b,8)
if __name__=="__main__":
    root=Path(sys.argv[1])
    if sys.argv[2]=="setup":prepare.setup(root,Path(sys.argv[3]))
    else:build(root,int(sys.argv[2]))
