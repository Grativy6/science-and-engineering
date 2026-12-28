"""Keep the small timing reports and identify regenerated RTL and sampled netlists."""
import sys,hashlib,shutil,tempfile,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
import retain
from prepare import digest
import ends
def keep(root,bits,dest):
    d=root/f"{bits}x8-plain"
    use=dest/f"{bits}x8"
    with tempfile.TemporaryDirectory() as wd:
        src=Path(wd)/"src"
        ends.sources(bits,src,8)
        saved=json.loads((d/"sources.json").read_bytes())
        for f in src.iterdir():
            if digest(f)!=saved[f.name]:raise ValueError(f.name)
    retain.bundle(root,dest,bits,8)
    shutil.copyfile(d/"sources.json",use/"sources.json")
    for test in ("tie","six"):
        if not (d/test/"margin.v").samefile(d/"margin.v"):raise ValueError(test)
        for ext in (".json",".tcl",".rpt"):
            shutil.copyfile(d/test/("margin"+ext),use/(test+ext))
    print("PASS re-export, archived all cases",bits)
if __name__=="__main__":keep(Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]))
