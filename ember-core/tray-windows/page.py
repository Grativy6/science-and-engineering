"""Drive a small interval explorer from the final cross-checked receipts."""
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
STUDY=HERE
PRIOR=HERE.parent/"skip-ahead"


def load(root,key):
    return json.loads((root/"results.json").read_bytes())[key]


def check(v):
    if not v:raise ValueError("run mismatch")


def page():
    charts=[]
    for i,bits in enumerate((32,33)):
        old,new=load(PRIOR,"compare")[i],load(STUDY,"compare")[i]
        before,after=load(PRIOR,"restart")[i],load(STUDY,"system")[i]
        net0,net1=load(PRIOR,"netlist")[i],load(STUDY,"structure")[i]
        check(all(t["bits"]==bits for t in [old,new,before,after,net0,net1]))
        check(old["ticks"][:6]==new["ticks"][:6] and old["ticks"][8]==new["ticks"][8])
        check(old["counts"]==new["counts"] and old["positions"]==new["positions"])
        a=sum(old["ticks"][6:8])
        b=sum(new["ticks"][6:8])
        extra=3 if bits==33 else 0
        check(len(before["trials"])==len(after["trials"])==i+11)
        for left,right in zip(before["trials"],after["trials"]):
            check(all(left[x]==right[x] for x in ("id","case","stock","capacity","job","result")))
            check(left["scan"]-right["scan"]==a-b)
            check(all(left[x]-right[x]==a-b-extra for x in ("decoded","armed","request","reply")))
        check(before["cuts"]["at_last_edge"]==after["cuts"]["at_last_edge"]==[3,None])
        check(after["cuts"]["stock"]==[17,18] and after["cuts"]["writes"]==1)
        charts.append(dict(bits=bits,old=before["trials"][0]["armed"],ready=after["trials"][0]["armed"],
            reply=after["trials"][0]["reply"],first=1+sum(new["ticks"][:6]),crate=new["ticks"][8],
            wide=new["ticks"][6],narrow=new["ticks"][7],trayBefore=a,trayAfter=b,
            logical=sum(new["counts"][6:8]),physical=new["tray_batches"],holes=new["holes"],
            ops0=sum(net0["operations"].values()),ops1=sum(net1["operations"].values())))
    witness=load(STUDY,"edges")
    check(all(r["tick"]==charts[1]["ready"]-1+r["live"] for r in witness["trials"]))
    data=dict(hardware=charts,proof=load(STUDY,"proof"),edges=witness)
    src=(HERE/"player.html.in").read_text(encoding="utf8")
    check(src.count("%%DATA%%")==1)
    return src.replace("%%DATA%%",json.dumps(data,separators=(",",":")))


if __name__=="__main__":
    html=page()
    if sys.argv[1:]==["--check"]:
        check(html==(HERE/"Tray-Windows.html").read_text(encoding="utf8"))
        print("PASS all earlier traces, interval counts, cold deltas, late veto and edge data")
    elif len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8",newline="\n") as f:f.write(html)
    else:raise SystemExit("Pass a fresh output file or --check")
