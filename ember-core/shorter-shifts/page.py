"""Cross-check the measurements before rendering the offline bench."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/"under-a-million"
CURRENT = HERE


def read(name, base=CURRENT):
    return json.loads((base/"results.json").read_bytes())[name]


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def get(rows, bits, lanes):
    selected = [v for v in rows if v["bits"]==bits and v["lanes"]==lanes]
    need(len(selected)==1, f"expected unique {bits} x {lanes}")
    return selected[0]


def same(first, second, fields):
    for name in fields.split():
        need(first[name] == second[name],name)


def bind():
    data = read("count")
    net, boots, walks, edges, pairs = [read(k) for k in ("cost","boots","checked-streams","edges","twins")]
    old_boot, old_walk, old_net = [read(k,PREVIOUS) for k in ("system","compare","final-structure")]
    costs=[]
    for bits, target in [(32,2),(33,1)]:
        for n in (1,8):
            prev = get(old_boot,bits,n)
            ready = prev["trials"][0]["armed"]
            need(ready==get(data["table"],bits,n)["before"],"baseline")
        ref = get(old_walk,bits,8)
        for n in (1,2):
            boot,r,s = [get(rows,bits,n) for rows in (boots,data["table"],walks)]
            same(ref,s,"positions blocks counts owner_checks holes tray_batches")
            need(ref["ticks"][:4]==s["ticks"][:4] and ref["ticks"][6:]==s["ticks"][6:],"unchanged sections")
            need(s["ticks"][4:6]==[r["align"],r["spare"]],"phase clocks")
            need(s["walk_done"]+420+(43 if bits==32 else 46)==r["ready"],"total edges")
            need(len(boot["trials"])==len(prev["trials"])==bits-21,"case count")
            for v, u in zip(boot["trials"],prev["trials"]):
                same(v,u,"case id stock capacity mode job result")
                need(v["scan"]==s["walk_done"] and v["armed"]==r["ready"] and v["reply"]==r["reply"],"test time")
            same(boot["cuts"],prev["cuts"],"identical_prefix at_last_edge stock writes")
            need(boot["cuts"]["recovery_arm"]==r["ready"],"cut recovery")
            need((r["reply"] < 500000) == (n>=target), "target crossing")
        for n in (1,2,8):
            info=get(net,bits,n)
            if n==8:
                same(info,get(old_net,bits,n),"operations inputs")
            costs.append([bits,n,sum(info["operations"].values()),info["depth"]])
        chosen=get(data["table"],bits,target)
        probes=get(edges,bits,target)["trials"]
        for new, old in zip(probes,read("limits",PREVIOUS)[bits-32]["trials"]):
            same(new,old,"test id live")
        need(len(probes)==(14 if bits==32 else 17),"boundary cases")
        need(all(v["decision"]-v["live"]==chosen["ready"]-1 for v in probes),"live vs invalid")
        pair=get(pairs,bits,target)
        a,b=pair["observed"]
        order=next(v for v in read("order") if v["bits"]==bits)
        need(order["changed"]==1524 and order["hold_to_value"]==order["value_to_hold"]==762 and
             order["first"]+761==a["id"] and order["past"]-1==b["id"],"permutation control")
        need(b["id"]-a["id"]==pair["length"]==762 and [a["result"],b["result"]]==[65535,1],"counterexample")
        for row in (a,b):
            need(row["armed"]==chosen["ready"] and row["reply"]==chosen["reply"],"twin boot")
    return dict(table=data["table"], costs=costs, pairs=pairs)


if __name__ == "__main__":
    payload = json.dumps(bind(), separators=(",",":"))
    template = (HERE/"player.html.in").read_text(encoding="utf8")
    need(template.count("@STATE@")==1,"insert data once")
    page = template.replace("@STATE@",payload)
    target=HERE/"Shorter-Shifts.html"
    if sys.argv[1:]==["--write"]:
        with target.open("x",encoding="utf8",newline="\n") as out:
            out.write(page)
    else:
        need(target.read_text(encoding="utf8")==page,"stale viewer")
    print("PASS all 16 schedules, 4 measured builds, 46 whole boots, 31 boundary probes, 4 mirror trials, 6 structural checks")
