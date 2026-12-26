"""Rebuild the public experiment in isolation. No model files required."""
from pathlib import Path
import json,sys,tempfile
import span,seams,proof

def generate():
    data={}
    for name,run in [("span",span.test),("seams",seams.sweep),("proof",proof.proofs)]:
        with tempfile.TemporaryDirectory(prefix="pecan-roll-") as tmp:
            data[name]=run(Path(tmp))
    return data

if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Choose a new JSON path")
    target=Path(sys.argv[1])
    if target.exists():raise SystemExit("Use a fresh output path")
    results=generate()
    with target.open("x",encoding="utf8") as f:json.dump(results,f,separators=(",",":"))
