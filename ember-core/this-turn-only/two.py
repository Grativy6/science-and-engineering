"""Execute the two-turn model bench with the public sparse ROM."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from simulate import execute,SOURCES

def clock():
    files=SOURCES[:8]+["this-turn-only/"+p for p in ("turn_guard.sv","turn_trials.sv","turns.cpp","two.cpp")]
    return [json.loads(line) for line in execute("turn_trials",files).splitlines()]

if __name__=="__main__":
    target=Path(sys.argv[1])
    if target.exists():raise SystemExit("Choose a new output path")
    result=clock()
    with target.open("x",encoding="utf-8") as f:json.dump(result,f,indent=1)
    for row in result:print(row["cycles"],row["tokens"],row["pins"][11])
