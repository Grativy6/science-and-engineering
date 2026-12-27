"""Cross-check the new readers against The Fork and bind an offline viewer."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
NOW=HERE
OLD=HERE.parent/"the-fork"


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
            ("streams","boots","cost","edges","early","pairs","proof","halve","depth")]
        prev,base,prior,oldcost=[read(n,OLD)[i] for n in ("walk","boots","edges","cost")]
        need(all(x["bits"]==bits for x in (s,b,c,e,early,trace,proof,halves,depth)),"format")
        same(s,prev,"blocks positions counts owner_checks holes")
        need(s["lanes"]==b["lanes"]==c["lanes"]==1,"lanes")
        need(proof["cuts"][1]==prev["split"],"prior boundary")
        paths=s["paths"]
        need([j["first"] for j in paths]==[1,*proof["cuts"]],"starts")
        need([j["last"]+1 for j in paths]==[*proof["cuts"],s["positions"]+1],"ends")
        need(all(j["active"]+j["pad"]+1==s["walk_done"] for j in paths),"time")
        ready=s["walk_done"]+2304+(43 if bits==32 else 46)
        need(ready==b["cuts"]["recovery_arm"] and ready+9<16384,"deadline")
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
            gap=read("gaps")
            need(gap["count"]==4608 and gap["first"]==paths[2]["first"] and gap["past"]==paths[2]["live"]
                 and gap["failed_tick"]==ready-1 and not gap["strobes"] and not gap["writes"],"reserved")
        pairs=trace["pairs"][3:]
        need(len(pairs)==6 and all(v["public_differences"]==0 and v["route_differences"] for v in pairs),"private routes")
        keys={}
        for pair in pairs:
            for side,id_ in zip(pair["routes"],pair["ids"],strict=True):
                need(paths[side]["first"]<=id_<=paths[side]["last"],"owner path")
                need(keys.setdefault(side,id_)==id_,"owner")
        for j,v in enumerate(paths):
            v["id"]=keys[j]
        t=proof["stats"]
        need(t["splits"]==halves["checks"] and t["latest"]==halves["peak"]==1547 and
             t["empty_halves"]==halves["zero"] and t["all_width_bound"]<=2304,"width search")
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
        out.append(dict(bits=bits,paths=paths,before=base["trials"][0]["armed"],ready=ready,
                        reply=ready+9,search=s["walk_done"],ops=sum(c["operations"].values()),
                        prior_ops=sum(oldcost["operations"].values()),trace_edges=pairs[0]["edges"],
                        samples=depth["longest"],bands=depth["groups"],checks=halves["checks"],
                        high=proof["worst"]["b"],early=early))
    return out


if __name__=="__main__":
    payload=json.dumps(data(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@DATA@")==1,"binding")
    output=source.replace("@DATA@",payload)
    p=HERE/"Four-Paths.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as f:f.write(output)
    else:need(p.read_text(encoding="utf8")==output,"stale")
    print("PASS all four paths, previous owner fixtures, timings, bisection steps, late faults and receipts")
