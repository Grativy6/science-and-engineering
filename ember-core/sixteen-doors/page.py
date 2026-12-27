"""Cross-check the new readers against The Eighth Turn and bind an offline viewer."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
NOW=HERE
OLD=HERE.parent/"the-eighth-turn"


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
            ("full","timing","structure","edges","early","pairs","arithmetic","sumcheck","depth")]
        prev,base,prior,oldcost=[read(n,OLD)[i] for n in ("streams","boots","edges","cost")]
        need(all(x["bits"]==bits for x in (s,b,c,e,early,trace,proof,halves,depth)),"format")
        same(s,prev,"blocks positions counts owner_checks holes")
        need(s["lanes"]==b["lanes"]==c["lanes"]==1,"lanes")
        budget=729 if bits==32 else 786
        need(len(proof["cuts"])==15 and len(s["paths"])==16,"exactly sixteen")
        need(proof["narrow"][-1]==(636 if i==0 else 786),"narrow budget")
        need(s["paths"][8-i]["first"]==prev["paths"][4]["first"],"tray restart")
        paths=s["paths"]
        need([j["first"] for j in paths]==[1,*proof["cuts"]],"starts")
        need([j["last"]+1 for j in paths]==[*proof["cuts"],s["positions"]+1],"ends")
        need(all(j["active"]+j["pad"]+1==s["walk_done"] for j in paths),"time")
        ready=s["walk_done"]+budget+(43 if bits==32 else 46)
        need(ready==b["cuts"]["recovery_arm"] and ready+9<4096,"deadline")
        need(early["lower_ready"]==ready-1 and early["upper_refused"]==ready-2 and
             early["upper_final_count"] and not early["upper_drain"],"negative control")
        for v,u in zip(b["trials"],base["trials"],strict=True):
            same(v,u,"id mode stock capacity job result")
            need(v["armed"]==ready and v["reply"]==ready+9,"timing")
        same(b["cuts"],base["cuts"],"at_last_edge stock writes identical_prefix")
        need(len(e["trials"])==(318 if i==0 else 313),"all probes")
        cases={v["test"]:v for v in e["trials"]}
        for old in prior["trials"]:
            same(cases[old["test"]],old,"id live")
        need(all(v["decision"]==ready-1+v["live"] for v in e["trials"]),"edge timing")
        if i==1:
            gaps=read("gaps")
            need([v["count"] for v in gaps]==[4608,3840,3328],"gap lengths")
            for gap,path in zip(gaps,paths[7:10],strict=True):
                need(gap["first"]==path["first"] and gap["past"]==path["live"] and
                     gap["failed_tick"]==ready-1 and not gap["strobes"] and not gap["writes"],"reserved")
        comparisons=trace["pairs"]
        pairs=comparisons[9:]
        for row,previous in zip(comparisons[:9],read("pairs",OLD)[i]["pairs"][:9],strict=True):
            same(row,previous,"ids replies holds writes public_differences")
        need(len(pairs)==120 and all(v["public_differences"]==0 and v["route_differences"]
             and v["holds"]==v["replies"]==4 and v["storage_differences"] for v in pairs),"private routes")
        need({tuple(v["routes"]) for v in pairs}=={(j,k) for k in range(16) for j in range(k)},"pair set")
        examples=read("sample")[i]
        need(len(examples)==18,"sample count")
        for j in range(0,18,3):
            v1,v2,v3=examples[j:j+3]
            for v in (v1,v2,v3):
                same(v,v3,"id depth stock capacity")
                need(v["armed"]==(v["budget"]>=v["depth"]) and
                     v["hit"]==v["armed"]*v["depth"],"private limit")
                need(v["decision"]==ready-budget+v["budget"]+v["armed"]-1,"decision")
            need(v3["budget"]==budget and v3["armed"],"default cap")
            if j<6:
                need([v1["budget"],v2["budget"]]==[16,17] and v3["depth"]==16+j//3 and
                     v2["tray"]==v3["tray"]==1 and v1["tray"]==(1 if j==0 else -1),"sixteen")
            else:
                need(v1["budget"]+1==v2["budget"]==v2["depth"] and
                     not v1["armed"] and v2["tray"]==v3["tray"]==65535,"deep slot")
        need(all(v["deepest"]<=budget for v in s["packets"] if v["tag"]!=12),"direct replay")
        need(halves["extra"]==12713,"forced coverage")
        t=proof["stats"]
        need(t["splits"]==halves["checks"] and t["latest"]==halves["peak"]==723 and
             t["empty_halves"]==halves["zero"] and t["all_width_bound"]==725,"width search")
        need(depth["loads"]==2*t["bands"]+10 and depth["resets"]==8,"depth coverage")
        for sample in depth["longest"]:
            need(sample["found"]==723 and sample["width"]==proof["worst"]["chosen"],"deep slot")
            offset=sample["initial"]
            used=0
            for row,step in zip(sample["halves"],proof["worst"]["steps"],strict=True):
                used+=step["edges"]
                need(row[:3]==[used,step["left"],step["mid"]] and
                     row[4:]==[step["weight"],offset],"subtotal")
                if offset>=row[4]:offset-=row[4]
            need(used+sample["phase"]+1==sample["found"],"leaf cost")
        original=read("bounds",OLD)[i]
        total=sum(v["active"] for v in paths)
        fixed=budget+(53 if i==0 else 56)
        need(original["rows"][15]["reply"]>4096,"previous bound")
        need(ready+9==max(v["active"] for v in paths)+fixed,"complete timing")
        need(sum(prev["ticks"])==original["work"] and total==sum(s["ticks"]),"work")
        need(sum(v["storage_differences"]>0 for v in comparisons)==129,"different writes")
        out.append(dict(bits=bits,paths=paths,work=total,old_work=original["work"],fixed=fixed,
                        bound=original["rows"][15]["reply"],old_fixed=original["fixed"],
                        ready=ready,reply=ready+9,search=s["walk_done"],budget=budget,
                        before=base["trials"][0]["armed"],ops=sum(c["operations"].values()),
                        previous_ops=sum(oldcost["operations"].values()),limits=c["paths"],
                        stats=t,steps=depth["longest"],m=proof["worst"]["m"],
                        checks=sum(v["samples"] for v in comparisons),examples=examples,
                        pairs=[[v["routes"],v["route_differences"],v["samples"],v["public_differences"]]
                               for v in pairs],early=early))
    return out

if __name__=="__main__":
    payload=json.dumps(data(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@DATA@")==1,"binding")
    output=source.replace("@DATA@",payload)
    p=HERE/"Sixteen-Doors.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as f:f.write(output)
    else:need(p.read_text(encoding="utf8")==output,"stale")
    print("PASS all sixteen routes, prior fixtures, 240 path pairs, residue sums, bounds, clocks and examples")
