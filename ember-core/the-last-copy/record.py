"""Rebuild the experiments with the public test packet."""
import json,sys,tempfile
from pathlib import Path
import faults,laps,proof

def generate():
    results={}
    for key,run in [("laps",laps.test),("faults",faults.test),("proof",proof.proof)]:
        with tempfile.TemporaryDirectory(prefix="last-copy-") as tmp:
            results[key]=run(Path(tmp))
    return results

if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Choose a fresh output file")
    path=Path(sys.argv[1])
    if path.exists():raise SystemExit("Choose a fresh output file")
    data=generate()
    with path.open("x",encoding="utf8") as f:json.dump(data,f,indent=1)
