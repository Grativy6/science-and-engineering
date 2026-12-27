"""End-to-end checks of the largest general-format tray family."""
from pathlib import Path
import tempfile,sys
from link import HERE,sources,PREV,EARLIER,run,build,need,json

def check(tmp):
    src=sources(tmp/"rtl",True)
    unit=build(tmp,33,"first_light",[str(v) for v in src+[PREV/p for p in EARLIER]+[HERE/"edges.cpp"]])
    evidence=json.loads(run(tmp,unit))
    tests=evidence["trials"]
    need(len(tests)==8 and len({e["match"] for e in tests})==1,"group")
    need(len({e["tick"]-e["live"] for e in tests})==1,"decision schedule")
    print("PASS",evidence,flush=True)
    return evidence

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tray-group-") as td:data=check(Path(td))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(data,f,indent=1)
