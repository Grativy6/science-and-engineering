"""Build the two-instance public ROM simulation and its controls."""
from shared import HERE,need
import json,sys
sys.path.insert(0,str(HERE.parent))
from simulate import SOURCES,execute

def clock():
    files=SOURCES[:8]+["just-the-messenger/messenger.sv"]+["two-desks/"+name for name in
              ("two_desks.sv","desk_lab.sv","desk.cpp","desk_demo.cpp")]
    results=[json.loads(line) for line in execute("desk_lab",files).splitlines()]
    need(len(results)==6,"clocked trials")
    return results

if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Supply a fresh JSON output path")
    target=HERE/sys.argv[1]
    if target.exists():raise SystemExit("Choose a new file")
    data=clock()
    with target.open("x",encoding="utf8") as out:json.dump(data,out,indent=1)
    for row in data:print(row["letter"],row["local"],row["actor"],row["events"])
