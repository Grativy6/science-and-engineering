"""Direct link twins. Separate wire failure from an honest stop and omit later link clocks."""
from pilot_root import *
import pilot_run as sim

def cases():
    for w in (1,2):
        for halt in (0,1):
            for fault in (0,1):
                meta,seq,_=sim.trial(w,"clean" if fault else "withdraw")
                meta["name"]=("jam_only" if fault else "stop_only")+("_paused" if halt else "")
                for t,e,a in seq:
                    a.update(direct_link=1,jam=int(fault and t>=911),tx_skip=int(halt and t>920),rx_skip=int(halt and t>920))
                yield meta,seq,1

def read(s):
    items=list(cases());_,rows=sim.parse(s,items,"low")
    results={}
    for w in (1,2):
        for paused in (False,True):
            suffix="_paused" if paused else ""
            a,b=[rows[f"{w}/{name}_only{suffix}"] for name in ("stop","jam")]
            need(a["first_fault"]==-1 and b["first_fault"]==(-1 if paused else 925),"alarm")
            for r in (a,b):
                need(not r["lit"] and r["writes"]==4 and r["permit_at_release"]==0 and r["alarm_at_release"]==0,"closure")
            # Observe only receiver pins and state. Exclude sender truth and drive.
            for p,q in zip(a["pins"],b["pins"],strict=True):
                need(p[0]==q[0],"time")
                if p[0]<=920:need(p[:3]+p[5:]==q[:3]+q[5:],"pair")
                if p[0]==920:need(p[3]==0 and q[3]==1 and p[5]==q[5]==1,"opposite sources")
                if paused and p[0]>920:need(p[6]==q[6]==0 and p[10]==q[10]==0,"held")
            paths=[]
            for r in (a,b):
                path=[[x[0],x[5],x[10]] for x in r["pins"] if x[1] and 905<=x[0]<=(920 if paused else 925)]
                paths.append(path)
            need(paths[0][:4]==paths[1][:4] and (paused or (paths[0][4]==[925,0,0] and paths[1][4]==[925,1,1])),"contrast")
            results[f"{w}/{int(paused)}"]=paths
    return results
def audit(base):
    q=base/"twins"
    from writer_results import get
    from edge_results import signature
    r=get(q/"pair.json");s=text(q/"pair.txt")
    need(r["log"]==digest(s) and r["inputs"]==signature(assemble,{"test.sv":sim.fixture(),
          "events.txt":sim.vectors(list(cases()))}),"twins")
    return read(s)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(sim.fixture());(d/"events.txt").write_text(sim.vectors(list(cases())))
        execute(d,"iverilog","-g2012","-s","pilot_trial","-Ppilot_trial.KIND=2","-o","sim",*files)
        s=execute(d,"vvp","sim");(out/"pair.txt").write_text(s)
        views=read(s)
        save(out/"pair.json",dict(inputs=pins(d,files+["events.txt"]),log=digest(s)))
        print("PASS",len(views),"paired traces, including clocks stopped after the release decision")
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
