"""Bind the public timing comparison and private fork examples to checked traces."""
from pathlib import Path
import sys,json

HERE=Path(__file__).resolve().parent
NOW=HERE
OLD=HERE.parent/"mirror-harvest"
SUN=HERE.parent/"sunflower-step"
SHORT=HERE.parent/"the-short-list"


def read(test,root=NOW):
    return json.loads((root/"results.json").read_bytes())[test]


def need(ok,x):
    if not ok:
        raise ValueError(x)


def same(a,b,fields):
    for k in fields.split():
        need(a[k]==b[k],k)


def data():
    rows=[]
    previous=read("full-packing",SUN)
    carry=read("carry")
    guard=read("receipts",SHORT)["trials"]
    historical=read("continuity",OLD)
    current=read("continuity")
    for i,bits in enumerate((32,33)):
        layout,walk,boot,net,edge,pair,early=[read(k)[i] for k in
                ("divide","walk","boots","cost","edges","pairs","early")]
        base=previous["scan"] if i else read("full-streams",OLD)
        earlier=previous["start"] if i else read("boots",OLD)
        old_edges=read("depths",SUN) if i else read("edges",OLD)
        old_cost=previous["cost"] if i else read("cost",OLD)
        need(all(v["bits"]==bits for v in (layout,walk,boot,net,edge,pair,early)),"bits")
        need(walk["lanes"]==boot["lanes"]==net["lanes"]==1,"lanes")
        same(walk,base,"positions blocks counts holes owner_checks")
        need(layout["split"]==walk["split"]==walk["last_low"]+1,"split")
        need(sum(layout[k] for k in ("simple","mass","aligned","spare"))+1==walk["split"],"derivation")
        times=[sum(walk["ticks"][:6]),sum(walk["ticks"][6:])]
        scan=walk["walk_done"]
        need(all(a+b+1==scan for a,b in zip(times,walk["pad"],strict=True)) and max(times)+1==scan,"timer")
        ready=scan+7424+(46 if i else 43)
        need(early["upper_refused"]==ready-2 and early["lower_ready"]==ready-1 and early["upper_final_count"]
             and not early["upper_drain"] and not early["upper_strobes"],"early timer")
        need(ready==boot["cuts"]["recovery_arm"] and ready+9<32768,"deadline")
        same(boot["cuts"],earlier["cuts"],"writes at_last_edge stock identical_prefix")
        for u,v in zip(boot["trials"],earlier["trials"],strict=True):
            same(u,v,"case id job mode result stock capacity")
            need(u["armed"]==ready and u["reply"]==ready+9,"reply")
        probes={v["test"]:v for v in edge["trials"]}
        for v in old_edges["trials"]:
            same(probes[v["test"]],v,"id live test")
        need(len(probes)==61+i and all(v["decision"]==ready-1+v["live"] for v in probes.values()),"probes")
        gap=walk["first_high"]-layout["split"]
        if i:
            gaps=read("gaps")
            need(gaps["count"]==gap==4608 and gaps["first"]==layout["split"] and
                 gaps["failed_tick"]==ready-1 and gaps["strobes"]==gaps["writes"]==0,"reserved")
        else:
            need(gap==0 and read("oracle")["totals"]["emitted"]==walk["counts"][8],"compact")
        need(carry["guard"][i]==guard,"route")
        for v,u in zip(current["mirrors"][i]["observed"],read("continuity",SHORT)["mirrors"][i]["observed"],strict=True):
            same(u,v,"id job mode result stock capacity")
            need(v["armed"]==ready,"mirror")
        comparison=pair["pairs"][-1]
        need(comparison["ids"][0]<layout["split"]<=comparison["ids"][1] and
             comparison["route_differences"] and comparison["drain_differences"] and not comparison["public_differences"],"pair")
        rows.append(dict(bits=bits,ready=ready,reply=ready+9,before=earlier["trials"][0]["armed"],scan=scan,
                         times=times,pad=walk["pad"],split=walk["split"],limit=walk["positions"],
                         gap=gap,cases=[probes[k] for k in ("last lower","first upper","first valid upper")],
                         pair=comparison,early=early,ops=sum(net["operations"].values()),
                         oldops=sum(old_cost["operations"].values())))
    for a,b in zip(current["movement"],historical["movement"],strict=True):
        same(a,b,"key mode rows questions")
        need(a["ready"]==rows[0]["ready"],"motion")
    return rows


if __name__=="__main__":
    payload=json.dumps(data(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@DATA@")==1,"data marker")
    text=source.replace("@DATA@",payload)
    out=HERE/"The-Fork.html"
    if sys.argv[1:]==["--write"]:
        with out.open("x",encoding="utf8",newline="\n") as f:
            f.write(text)
    else:
        need(text==out.read_text(encoding="utf8"),"stale viewer")
    print("PASS both timers, cuts, holes, opposite-route observations and all prior fixtures")
