"""Fresh three-lane RTL simulation with the synthetic ROM and prerecorded draft."""
import json,sys
from common import HERE,need
sys.path.insert(0,str(HERE.parent))
from simulate import SOURCES,execute

def clock():
    files=SOURCES[:8]+["just-the-messenger/"+f for f in ("messenger.sv","live_mail.sv","live.cpp","mail_demo.cpp")]
    runs=[]
    names="ready run credit ask spend display in_mail notice".split()
    for line in execute("live_mail",files).splitlines():
        row=json.loads(line)
        row["samples"]=[dict(zip(names,s)) for s in row["samples"]]
        runs.append(row)
    need(len(runs)==2,"two modes")
    return runs

if __name__=="__main__":
    path=HERE/sys.argv[1]
    if path.exists():raise SystemExit("Choose a fresh path")
    data=clock()
    with path.open("x",encoding="utf8") as f:json.dump(data,f,indent=1)
    for r in data:print(r["mode"],r["ids"],r["cycles"],r["samples"][4])
