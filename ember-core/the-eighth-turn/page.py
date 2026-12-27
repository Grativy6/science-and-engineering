"""Cross-check the new readers against Four Paths and bind an offline viewer."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
NOW=HERE
OLD=HERE.parent/"four-paths"


def read(name,where=NOW):
    return json.loads((where/"results.json").read_bytes())[name]


def need(condition,msg):
    if not condition:raise ValueError(msg)


def same(a,b,names):
    for k in names.split():
        need(a[k]==b[k],k)


def data():
    out=[]
    carry=read("carry")
    before=read("carry",OLD)
    need(carry["guard"]==before["guard"] and carry["cuts"]["pending"]==398,"carry")
    for group in ("movement","mirrors"):
        for a,b in zip(read("continuity")[group],read("continuity",OLD)[group],strict=True):
            if group=="movement":same(a,b,"key mode rows questions")
            else:
                for v,u in zip(a["observed"],b["observed"],strict=True):
                    same(v,u,"id stock capacity mode job result")
    for i,bits in enumerate((32,33)):
        s,b,c,e,early,trace,proof,halves,depth=[read(n)[i] for n in
            ("streams","boots","cost","edges","early","pairs","widths","halve","seams")]
        prev,base,prior,oldcost=[read(n,OLD)[i] for n in ("streams","boots","edges","cost")]
        need(all(x["bits"]==bits for x in (s,b,c,e,early,trace,proof,halves,depth)),"format")
        same(s,prev,"blocks positions counts owner_checks holes")
        need(s["lanes"]==b["lanes"]==c["lanes"]==1,"lanes")
        need(proof["cuts"][1::2]==[v["first"] for v in prev["paths"][1:]],"prior boundary")
        paths=s["paths"]
        need([j["first"] for j in paths]==[1,*proof["cuts"]],"starts")
        need([j["last"]+1 for j in paths]==[*proof["cuts"],s["positions"]+1],"ends")
        need(all(j["active"]+j["pad"]+1==s["walk_done"] for j in paths),"time")
        ready=s["walk_done"]+1368+(43 if bits==32 else 46)
        need(ready==b["cuts"]["recovery_arm"] and ready+9<8192,"deadline")
        need(early["lower_ready"]==ready-1 and early["upper_refused"]==ready-2 and
             early["upper_final_count"] and not early["upper_drain"],"negative control")
        for v,u in zip(b["trials"],base["trials"],strict=True):
            same(v,u,"id mode stock capacity job result")
            need(v["armed"]==ready and v["reply"]==ready+9,"timing")
        same(b["cuts"],base["cuts"],"at_last_edge stock writes identical_prefix")
        cases={v["test"]:v for v in e["trials"]}
        for old in prior["trials"]:
            same(cases[old["test"]],old,"id live")
        need(all(v["decision"]==ready-1+v["live"] for v in e["trials"]),"edge timing")
        if i==1:
            gaps=read("gaps")
            need([v["count"] for v in gaps]==[4608,3328],"gap lengths")
            for gap,path in zip(gaps,paths[4:6],strict=True):
                need(gap["first"]==path["first"] and gap["past"]==path["live"] and
                     gap["failed_tick"]==ready-1 and not gap["strobes"] and not gap["writes"],"reserved")
        comparisons=trace["pairs"]
        pairs=comparisons[9:]
        for row,previous in zip(comparisons[:9],read("pairs",OLD)[i]["pairs"],strict=True):
            same(row,previous,"ids replies holds writes public_differences")
        need(len(pairs)==28 and all(v["public_differences"]==0 and v["route_differences"]
             and v["holds"]==v["replies"]==4 and v["storage_differences"] for v in pairs),"private routes")
        need({tuple(v["routes"]) for v in pairs}=={(j,k) for k in range(8) for j in range(k)},"pair set")
        examples=read("seventeen")[i]
        need(len(examples)==15,"sample count")
        for j in range(0,15,3):
            v1,v2,v3=examples[j:j+3]
            for v in (v1,v2,v3):
                same(v,v3,"id depth stock capacity")
                need(v["armed"]==(v["budget"]>=v["depth"]) and
                     v["hit"]==v["armed"]*v["depth"],"private limit")
                need(v["decision"]==ready-1368+v["budget"]+v["armed"]-1,"decision")
            need(v3["budget"]==1368 and v3["armed"],"default cap")
            if j<6:
                need([v1["budget"],v2["budget"]]==[16,17] and v3["depth"]==16+j//3 and
                     v2["tray"]==v3["tray"]==1 and v1["tray"]==(1 if j==0 else -1),"sixteen")
            else:
                need(v1["budget"]+1==v2["budget"]==v2["depth"] and
                     not v1["armed"] and v2["tray"]==v3["tray"]==65535,"deep slot")
        need(all(v["deepest"]<=1368 for v in s["packets"] if v["tag"]!=12),"direct replay")
        need(max(v["deepest"] for v in s["packets"] if v["tag"]==(15 if i==0 else 11))==1363,"narrow")
        legacy=read("depth")[i]
        need(legacy["groups"]==prev["physical"][5] and legacy["longest"]==depth["longest"],"old endpoints")
        keys={}
        for pair in pairs:
            for side,id_ in zip(pair["routes"],pair["ids"],strict=True):
                need(paths[side]["first"]<=id_<=paths[side]["last"],"owner path")
                need(keys.setdefault(side,id_)==id_,"owner")
        for j,v in enumerate(paths):
            v["id"]=keys[j]
        t=proof["stats"]
        need(t["splits"]==halves["checks"] and t["latest"]==halves["peak"]==1363 and
             t["empty_halves"]==halves["zero"] and t["all_width_bound"]<=1368,"width search")
        need(depth["loads"]==2*t["bands"]+10 and depth["resets"]==8,"depth coverage")
        for sample in depth["longest"]:
            need(sample["found"]==t["latest"] and sample["width"]==proof["worst"]["chosen"],"deep slot")
            offset=sample["initial"]
            used=0
            for row,p in zip(sample["halves"],proof["worst"]["steps"],strict=True):
                used+=p["edges"]
                need(row[0]==used and row[1]==p["left"] and row[2]==p["mid"] and
                     row[4]==p["weight"] and row[5]==offset,"half")
                if offset>=row[4]:offset-=row[4]
            need(used+sample["phase"]+1==sample["found"],"leaf cost")
        bound=read("bounds")[i]
        need(bound["bits"]==bits and bound["work"]==sum(p["active"] for p in paths)
             and bound["fixed"]==ready+9-max(p["active"] for p in paths),"partition")
        need(all(row["reply"]==bound["fixed"]+(bound["work"]+j-1)//j
                 for j,row in enumerate(bound["rows"],1)),"average cost")
        out.append(dict(bound=bound,bits=bits,paths=paths,before=base["trials"][0]["armed"],ready=ready,
                        reply=ready+9,search=s["walk_done"],ops=sum(c["operations"].values()),
                        prior_ops=sum(oldcost["operations"].values()),trace_edges=pairs[0]["edges"],
                        samples=depth["longest"],bands=depth["groups"],examples=examples,blocks=s["blocks"],positions=s["positions"],
                        samples_checked=sum(v["samples"] for v in comparisons),
                        traces=[dict(routes=v["routes"],route=v["route_differences"],drain=v["drain_differences"],
                                     public=v["public_differences"],points=v["samples"]) for v in pairs],checks=halves["checks"],
                        high=proof["worst"]["b"],early=early))
    return out


if __name__=="__main__":
    payload=json.dumps(data(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@DATA@")==1,"binding")
    output=source.replace("@DATA@",payload)
    p=HERE/"The-Eighth-Turn.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as f:f.write(output)
    else:need(p.read_text(encoding="utf8")==output,"stale")
    print("PASS all eight paths, previous owner fixtures, timings, bisection steps, late faults and timed examples")
