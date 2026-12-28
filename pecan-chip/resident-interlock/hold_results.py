"""Audit owner contact experiments, then build the inspector from traces."""
from pathlib import Path
import hashlib,sys,json,tempfile,subprocess as sp
from hold_root import HERE,ROOT,NAMES,emit,sha,need
from hold_run import judge
from hold_price import project
from hold_check import TASKS
from review_results import get,text,TOOLS
def check(root=ROOT):
    p=get(root/"proof/proof.json");t=get(root/"pulses/runs.json");g=get(root/"gates/size.json")
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);files=emit(d)
        pins={f:hashlib.sha256(text(d/f).encode()).hexdigest() for f in files}
    need(pins==p["inputs"]==t["inputs"]==g["inputs"],"generated source drift")
    need(sha(HERE/"hold_test.sv")==t["fixture"] and sha(HERE/"hold_proof.sv")==p["monitor"],"fixtures")
    need(p["abc"]==g["abc"],"ABC")
    for z,(c,j,prove) in zip(p["checks"],TASKS,strict=True):
        key=c+str(j);need(key==z["name"],key)
        log=text(root/"proof"/(key+".txt"))
        if prove:need("Status = 1" in log and "Property proved" in log and z["frame"] is None,key)
        else:need("Status = 0" in log and f"asserted in frame {z['frame']}" in log,key)
    cells={n:[] for n in NAMES}
    for z in g["tests"]:
        name=z["name"]
        need(bool(cells[name])==z["reverse"] and z["count"]["ff"]==46+(name=="shadow"),name)
        resets=z["connections"]["resets"]
        need("seen" not in resets and "sample_ok" not in resets and resets["owner_live"]==2+(name=="shadow"),name)
        transcript=project(text(root/"pulses"/(name+".txt")))
        need(z["lines"]==len(transcript)==5305 and z["transcript"]==hashlib.sha256("\n".join(transcript).encode()).hexdigest(),name)
        cells[name].append(z["count"])
    need(all(len(cells[n])==(0 if n=="retry" else 2) for n in NAMES),"build rows")
    for name in NAMES:
        z=judge(text(root/"pulses"/(name+".txt")),name)
        need(t["data"][name]==z and z["counts"]["unrelated"]==2520,name)
        need(z["counts"]["prepress_misses"]==dict(dated=360,shadow=0,hold=0,retry=240)[name],name)
    need(project(text(root/"pulses/hold.txt"))==project(text(root/"pulses/shadow.txt")),"latch vs reuse")
    print("PASS 17,136 scripted comparisons, 408 captured histories, six matched gate-level transcripts")
    print("PASS two clock-aware proofs, two failures, positive start and new start after interruption and reboot")
    return dict(runs=t["data"],cells=cells)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="offer-replay-") as td:
        d=Path(td)
        for task,target in (("hold_check","proof"),("hold_run","pulses"),("hold_price","gates")):
            extras=[d/"pulses"] if task=="hold_price" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(task+".py"),d/target,*extras],
                timeout=160,cwd=HERE,check=True)
        need(check(d)==check(),"receiver replay")
        for n in ("proof/proof.json","pulses/runs.json","gates/size.json"):
            need(get(d/n)==get(ROOT/n),n)
        print("PASS cold rebuild, AIGs, controls and mapped-cell replay")
def page():
    src=text(HERE/"hold.in")
    base=text(HERE/"wire.in")
    for name in ("style","nav"):
        block=base[base.index("<"+name):base.index("</"+name+">")+len(name)+3]
        src=src.replace("__"+name.upper()+"__",block)
    need(src.count("__DATA__")==1,"template")
    return src.replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("hold_results.py [--all | --write]")
    html=page();f=HERE/"Hold-the-Stop.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
