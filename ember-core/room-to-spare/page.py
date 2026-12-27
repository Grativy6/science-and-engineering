"""Bind the offline workbench to the measured readers and the old code order."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
CURRENT=HERE
OLD=HERE.parent/"the-last-crate"


def read(name,folder=CURRENT):
    return json.loads((folder/"results.json").read_bytes())[name]


def need(condition,reason):
    if not condition:
        raise ValueError(reason)


def same(a,b,names):
    for k in names.split():
        need(a[k]==b[k],k)


def bind():
    runs=read("continuity")
    result=[]
    for i,bits in enumerate((32,33)):
        b,s,r,p,h=[read(k)[i] for k in ("budget","streams-1","boots","cost","final-edges")]
        old,base,cost,earlier,pair=[read("final-"+k,OLD)[i] for k in ("streams","boots","cost","edges","twins")]
        need(all(v["bits"]==bits and v["lanes"]==1 for v in [s,r,p,h,old,base,cost]),"build")
        same(s,old,"blocks counts positions owner_checks holes")
        ticks=s["ticks"]
        need(ticks[:5]==old["ticks"][:5] and ticks[7]==old["ticks"][7],"retained sections")
        need(b["best"][1]==7424 and b["tried"]==7463 and b["best"][2]+924==ticks[5],"width budget")
        tag={e["tag"]:e for e in s["packets"]}
        need(tag[12]["groups"]==b["stats"]["nonempty"] and tag[12]["valid"]==b["stats"]["kept"],"band accounting")
        grouped=sum(old["ticks"][6:])-sum(ticks[6:])
        need(grouped==(tag[13]["valid"]-tag[13]["groups"] if bits==32 else tag[14]["valid"]),"savings")
        ready=r["cuts"]["recovery_arm"]
        need(ready==s["walk_done"]+7424+(43 if bits==32 else 46)==b["standalone"]-grouped,"clock ledger")
        need(ready+9<400000 and r["cuts"]["fault_tick"]==ready-1,"deadline")
        same(r["cuts"],base["cuts"],"at_last_edge writes stock identical_prefix")
        for a,prior in zip(r["trials"],base["trials"],strict=True):
            same(a,prior,"case id mode stock capacity job result")
            need(a["armed"]==ready and a["reply"]==ready+9,"reply")
        for a,prior in zip(h["trials"][:-6],earlier["trials"],strict=True):
            same(a,prior,"id live test")
        need(all(a["decision"]==ready-1+a["live"] for a in h["trials"]),"probe deadline")
        need([v["live"] for v in h["trials"][-6:]]==[1,1,0,0,0,0],"adversarial timing")
        for a,prior in zip(runs["mirrors"][i]["observed"],pair["observed"],strict=True):
            same(a,prior,"id mode stock capacity job result")
            need(a["armed"]==ready,"mirror")
        result.append(dict(bits=bits,ready=ready,old=base["cuts"]["recovery_arm"],
                           grouped=grouped,endpoint=ticks[5]-924,steps=ticks,prior=old["ticks"],
                           cells=sum(p["operations"].values()),cellsBefore=sum(cost["operations"].values()),
                           samples=b["choices"],packets=tag))
    for a,prior in zip(runs["movement"],read("follow",OLD),strict=True):
        same(a,prior,"key mode rows questions")
        need(a["ready"]==result[0]["ready"],"movement")
    return result


if __name__=="__main__":
    payload=json.dumps(bind(),separators=(",",":"))
    template=(HERE/"player.html.in").read_text(encoding="utf8")
    need(template.count("@STATE@")==1,"binding")
    text=template.replace("@STATE@",payload)
    target=HERE/"Room-to-Spare.html"
    if sys.argv[1:]==["--write"]:
        with target.open("x",encoding="utf8",newline="\n") as out:
            out.write(text)
    else:
        need(target.read_text(encoding="utf8")==text,"stale page")
    print("PASS timings, address counts, both schedules, costs, permission checks and owner replies")
