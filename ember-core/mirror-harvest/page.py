"""Reconcile the independent counts, whole boots and the one-tray examples."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
HERE_RUN=HERE
PREV=HERE.parent/"the-short-list"
SUN=HERE.parent/"sunflower-step"


def read(name,root=HERE_RUN):
    return json.loads((root/"results.json").read_bytes())[name]


def need(x,why):
    if not x:
        raise ValueError(why)


def same(a,b,names):
    for k in names.split():
        need(a[k]==b[k],k)


def reconcile():
    r,b,math,oracle,net,tests,carry,history,samples=[read(k) for k in
        ("full-streams","boots","count","oracle","cost","edges","checked-carry","continuity","orchard")]
    old,prior,cost,base_tests=[read(k,PREV)[0] for k in ("streams","boots","cost","edges")]
    general=read("full-packing",SUN)["start"]
    ref=read("continuity",PREV)
    for v in (r,b,net,tests,old,prior,cost):
        need(v["bits"]==32 and v["lanes"]==1,"configuration")
    same(old,r,"blocks positions counts owner_checks holes")
    need(r["positions"]==4201456087 and r["blocks"]==790311,"format")
    ticks=r["ticks"]
    need(ticks[:3]==old["ticks"][:3] and ticks[5:7]==old["ticks"][5:7],"fixed stages")
    need(ticks[3]==128+math["mass_ticks"] and
         ticks[4]==math["exception_ticks"]+math["regular_ticks"],"prefix")
    need(ticks[7]==2*math["axes"]+1 and r["counts"][7]==math["narrow_entries"],"axis")
    need(ticks[8]==oracle["ticks"]==carry["cuts"]["stage_ticks"],"tail timing")
    need(r["physical"][8]==carry["cuts"]["physical_packets"]==7652,"physical packets")
    need(r["counts"][8]==oracle["totals"]["emitted"]==49392,"logical entries")
    need(len(carry["cuts"]["late"])==4 and
         carry["cuts"]["compared_edges"]==ticks[8]*carry["cuts"]["pending"],"resets")
    ready=1+sum(ticks)+7424+43
    need(b["cuts"]["recovery_arm"]==ready and ready+9<65536 and r["walk_done"]+7467==ready,"clock")
    same(b["cuts"],prior["cuts"],"writes at_last_edge identical_prefix stock")
    for current,original in zip(b["trials"],prior["trials"],strict=True):
        same(current,original,"id case job mode stock capacity result")
        need(current["armed"]==ready and current["reply"]==ready+9,"cold load")
    need(carry["guard"]==read("receipts",PREV)["trials"],"guard")
    need(len(carry["paired"])==2 and all(v["public_differences"]==0 for v in carry["paired"]),"public pins")
    for a,z in zip(history["movement"],ref["movement"],strict=True):
        same(a,z,"key rows mode questions")
        need(a["ready"]==ready,"owner")
    for a,z in zip(history["mirrors"][0]["observed"],ref["mirrors"][0]["observed"],strict=True):
        same(a,z,"id job stock capacity result")
    for a,z in zip(tests["trials"][:22],base_tests["trials"],strict=True):
        same(a,z,"id test live")
    need(all(v["decision"]==ready+v["live"]-1 for v in tests["trials"]),"edges")
    groups={v["tag"]:v for v in r["packets"]}
    pins={v["test"]:v for v in tests["trials"]}
    for tag in (9,10,12,13,14,15):
        ok,bad=pins[f"new tag {tag}"],pins[f"changed tag {tag}"]
        need(ok["id"]==bad["id"]==groups[tag]["id"] and ok["live"] and not bad["live"],"deep probe")
    cursor=samples["rows"][0]["first"]
    for f,v in enumerate(samples["rows"]):
        values=[k-f%k for k in (2,3,7)]
        spread=max(values)-min(values)
        need(v["phase"]==f and v["stock"]==values,"geometry")
        need(v["span"]==(3*(256-spread) if spread else 0),"layout")
        if spread:
            need(v["first"]==cursor and v["tray"]==1,"private replay")
        cursor+=v["span"]
    a,z=samples["seam"]
    need(len(samples["rows"])==42 and a["key"]+1==cursor==z["key"] and a["match"]<z["match"],"boundary")
    return dict(ready=ready,was=prior["cuts"]["recovery_arm"],general=general["cuts"]["recovery_arm"],
                before=old["ticks"],after=ticks,ops=sum(net["operations"].values()),was_ops=sum(cost["operations"].values()),
                samples=samples,cuts=carry["cuts"]["pending"],pairs=carry["paired"])


if __name__=="__main__":
    payload=json.dumps(reconcile(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@DATA@")==1,"data marker")
    page=source.replace("@DATA@",payload)
    p=HERE/"Mirror-Harvest.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as out:
            out.write(page)
    else:
        need(p.read_text(encoding="utf8")==page,"stale viewer")
    print("PASS boot times, ordered address counts, all packet types, reset sweeps, owner traces, 42 phases and paired boundary")
