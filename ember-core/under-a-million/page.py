"""Bind the test player to the verified cold boots, schedules and boundaries."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
NEW=HERE
PRIOR=HERE.parent/"tray-windows"

def load(parent,name):
    return json.loads((parent/"results.json").read_bytes())[name]

def need(ok):
    if not ok:raise ValueError("receipt mismatch")

def page():
    records=[]
    proof=load(NEW,"proof")
    a,b=proof["anchor"],proof["spare"]
    scans=load(NEW,"compare")
    runs=load(NEW,"system")
    structures=load(NEW,"final-structure")
    for i,(bits,n) in enumerate(((32,1),(32,8),(33,1),(33,8))):
        baseline=load(PRIOR,"compare")[bits-32]
        previous=load(PRIOR,"system")[bits-32]["trials"]
        old_net=load(PRIOR,"structure")[bits-32]
        tr,r,net=scans[i],runs[i],structures[i]
        need(all(d["bits"]==bits and d["lanes"]==n for d in (tr,r,net)))
        need(tr["ticks"][6:]==baseline["ticks"][6:] and tr["counts"]==baseline["counts"])
        need(tr["positions"]==baseline["positions"] and tr["blocks"]==baseline["blocks"])
        need(tr["ticks"][3]==128+(a["mass_bands"] if bits==32 else a["masks"]))
        need(tr["ticks"][4]==(a[f"align_ticks_{n}"] if bits==32 else a["align_groups_33"]))
        need(tr["ticks"][5]==b[f"lane_ticks_{n}"]+b["period_ticks"])
        need(len(r["trials"])==len(previous)==bits-21)
        for x,y in zip(previous,r["trials"]):
            need(all(x[field]==y[field] for field in ("id","case","job","result","stock","capacity","mode")))
            need(y["scan"]==tr["walk_done"] and y["armed"]+9==y["reply"]<1000000)
            need(y["armed"]==y["scan"]+420+(43 if bits==32 else 46))
        cuts=r["cuts"]
        need(cuts["stock"]==[17,18] and cuts["writes"]==1 and cuts["at_last_edge"]==[3,None])
        need(r["trials"][0]["armed"]==cuts["recovery_arm"])
        records.append(dict(bits=bits,lanes=n,old=previous[0]["armed"],ready=cuts["recovery_arm"],
            reply=r["trials"][0]["reply"],scan=tr["walk_done"],stages=tr["ticks"],
            old_ops=sum(old_net["operations"].values()),ops=sum(net["operations"].values()),
            groups=tr["prefix_groups"],entries=tr["prefix_checks"],trials=len(previous)))
    tests=load(NEW,"limits")
    for i,test in enumerate(tests):
        need(test["past_end"]-test["first"]==(585060,752640)[i])
        need(all(t["decision"]==records[2*i+1]["ready"]-1+t["live"] for t in test["trials"]))
    html=(HERE/"player.html.in").read_text(encoding="utf8")
    need(html.count("%%RUNS%%")==1)
    return html.replace("%%RUNS%%",json.dumps(dict(records=records,examples=tests),separators=(",",":")))

if __name__=="__main__":
    html=page()
    if sys.argv[1:]==["--check"]:
        need((HERE/"Under-a-Million.html").read_text(encoding="utf8")==html)
        print("PASS all 46 prior comparisons, accounting, responses, limits and costs")
    elif len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8",newline="\n") as f:f.write(html)
    else:raise SystemExit("Pass a new output path or --check")
