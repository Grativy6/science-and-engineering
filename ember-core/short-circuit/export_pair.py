"""Export just the two selected full readers to a fresh folder per format."""
from pathlib import Path
import sys
import ranked,scaled
import hashlib,json
REC=Path(__file__).resolve().parent
def read(path):
    return json.loads(path.read_bytes())
def check(ok,reason):
    if not ok:raise ValueError(reason)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def sources(bits,folder):
    module={32:ranked,33:scaled}[bits]
    cases=read(REC/"results.json")
    row=cases[bits-32]
    check(row["rows"][row["best"]]["version"]==module.__name__,"winner")
    files=module.sources(bits,folder)
    ref=read(REC/"survey.json")["exports"][module.__name__+str(bits)]["files"]
    check({f.name:digest(f) for f in folder.iterdir()}==
          {k:v for k,v in ref.items() if k not in ("load.constr","init.ys")},"export")
    return files
if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1] not in ("32","33"):
        raise SystemExit("Use 32 or 33 and a fresh output directory")
    for f in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):print(f.name)
