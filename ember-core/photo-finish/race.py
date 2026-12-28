"""Replay the selected arithmetic on the final gates and check equal wall times."""
from pathlib import Path
import sys, json, tempfile, shutil
HERE=Path(__file__).resolve().parent
BOTH=HERE.parent/"both-ends"
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
import timing, logic, retain, prepare
sys.path.insert(0,str(HERE.parent/"both-ends"))
import ends
def get(p):return json.loads(p.read_bytes())
def elapsed(bits,r):
    other=get(BOTH/"replays.json")["lower"]
    case,=[x for x in other if x["bits"]==bits and x["rate"]==r]
    t=ends.schedule(bits,r)
    if case["reply"]!=t["reply"] or case["private_steps"]!=t["work"]:raise ValueError("compiled schedule")
    return case["reply"]-1
def replay(root,b,r):
    # Give the former two/four-edge harness the new measured cycles.
    with tempfile.TemporaryDirectory() as td:
        logic.REC=Path(td)
        (logic.REC/"results.json").write_text(json.dumps({"bench":get(BOTH/"replays.json")["lower"]}))
        logic.replay(root,b,r)
def test(root,b,r,key):
    d=root/f"{b}x{r}-plain"
    job=d/key
    job.mkdir()
    net=job/"margin.v"
    net.hardlink_to(d/"margin.v")
    if key=="eight":
        us=get(BOTH/"results.json")[b-32]["timing"]["us"]
    elif key=="middle":
        us=sum(get(root/f"{b}x{q}-plain"/"margin.json")["required"]*elapsed(b,q) for q in (2,4))/2000
    else:raise ValueError(key)
    period=round(us*1000/elapsed(b,r),6)
    z=timing.time_net(root,net,r,period,"margin",False,False,True)
    timing.require(z["min"]["slack"]>0 and z["slew_fails"]==0,"hold or transition")
    print(key,b,r,us,"us",flush=True)
def keep(root,b,r,out):
    d=root/f"{b}x{r}-plain"
    target=out/f"{b}x{r}"
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"src"
        ends.sources(b,p,r)
        hashes=get(d/"sources.json")
        for f in p.iterdir():
            if prepare.digest(f)!=hashes[f.name]:raise ValueError(f.name)
    retain.bundle(root,out,b,r)
    shutil.copyfile(d/"sources.json",target/"sources.json")
    for tag in ("eight","middle"):
        if not (d/tag/"margin.v").samefile(d/"margin.v"):raise ValueError(tag)
        for ext in (".rpt",".json",".tcl"):
            shutil.copyfile(d/tag/("margin"+ext),target/(tag+ext))
if __name__=="__main__":
    cmd=sys.argv[1]
    root=Path(sys.argv[2])
    b,r=map(int,sys.argv[3:5])
    if cmd=="keep":keep(root,b,r,Path(sys.argv[5]))
    elif cmd=="check":
        replay(root,b,r)
        test(root,b,r,"eight")
    else:test(root,b,r,cmd)
