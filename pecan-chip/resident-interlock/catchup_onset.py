"""Move one persistent fault between the two decision edges. Check the last revealing probe."""
from catchup_root import *
from writer_results import get,TOOLS
from edge_results import signature
import catchup_run as sim,subprocess as sp
from itertools import product

def cases():
    for w,(j,speed),stop,t in product((1,2),(("A1",1),("B0",2)),(937,938,940),range(920,941)):
        yield sim.trial(w,"grid",j,t,stop,speed)
def score(items,raw):
    rows=sim.read(raw,items);windows={}
    for m,_ in items:
        z=rows[m["key"]];at=m["at"];s=m["stop"]
        # In Slow B, A is stuck at 1. In Slow A, B is stuck at 0.
        # Both values match 10 but disagree with the forced 01.
        missed=at<=925
        late=s>937
        need(z["lit"]==z["rises"]==int(late and not missed),("blink",m))
        need(z["first"]==(925 if missed else 945 if late else 940),("alarm",m,z["first"]))
        need(z["writes"]==4 and z["vote"]==560 and z["bank"]==(15 if m["w"]==1 else 113),m)
        need(z["pins"][5][5]==(2 if late else 3 if m["jam"]=="A1" else 0),m)
        windows.setdefault(str(s),[]).append(z["lit"])
    counts={k:sum(v) for k,v in windows.items()}
    need(counts=={"937":0,"938":60,"940":60},"windows")
    return counts
def run(out):
    out.mkdir();items=list(cases())
    with tempfile.TemporaryDirectory(prefix="shift-pin-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(sim.fixture());(d/"events.txt").write_text(sim.vectors(items))
        execute(d,"iverilog","-g2012","-s","catchup_trial","-Pcatchup_trial.KIND=0","-o","sim",*files)
        raw=execute(d,"vvp","sim");(out/"wait.txt").write_text(raw)
        counts=score(items,raw)
        save(out/"counts.json",dict(inputs=pins(d,files+["events.txt"]),starts=counts,trace=digest(raw)))
def verify(out):
    items=list(cases());doc=get(out/"counts.json");raw=text(out/"wait.txt")
    need(doc["inputs"]==signature(assemble,{"test.sv":sim.fixture(),"events.txt":sim.vectors(items)}),"inputs")
    need(doc["trace"]==digest(raw) and doc["starts"]==score(items,raw),"verdict")
    print("PASS",len(items),"additional last-probe trials",doc["starts"])
    return doc
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:
        with tempfile.TemporaryDirectory() as tmp:
            fresh=Path(tmp)/"onset"
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B",Path(__file__).resolve(),fresh],cwd=HERE,check=True,timeout=120)
            need(verify(fresh)==verify(ROOT/"onset"),"fresh onset")
    elif len(sys.argv)==2:run(Path(sys.argv[1]).resolve())
    else:verify(ROOT/"onset")
