"""Run the offline exhaustive comparison using the unchanged original headers."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
HERE=Path(__file__).resolve().parent

def proof():
    with tempfile.TemporaryDirectory(prefix="tray-formula-") as td:
        exe=Path(td)/"check"
        sp.run(["g++","-std=c++17","-O3","-fno-jump-tables","-I",HERE.parent/"no-catalog",
                HERE/"proof.cpp","-o",exe],check=True)
        result=json.loads(sp.check_output([exe],text=True,timeout=120))
    print(result,flush=True)
    return result

if __name__=="__main__":
    data=proof()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(data,f,indent=1)
