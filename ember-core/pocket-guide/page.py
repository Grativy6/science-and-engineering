"""Check the read-only guide against the optimizer and recorded clock traces."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
NOW=HERE
OLD=HERE.parent/"sixteen-doors"


def load(key,root=NOW):
    return json.loads((root/"results.json").read_bytes())[key]


def need(test,msg):
    if not test:raise ValueError(msg)


def same(a,b,keys):
    for k in keys.split():
        need(a[k]==b[k],k)


def data():
    out=[]
    image=json.loads((HERE/"image.json").read_bytes())
    a,b=load("carry"),load("carry",OLD)
    same(a,b,"guard")
    same(a["cuts"],b["cuts"],"late pending physical_packets")
    for group in ("movement","mirrors"):
        for a,b in zip(load("continuity")[group],load("continuity",OLD)[group],strict=True):
            if group=="movement":same(a,b,"key mode rows questions")
            else:
                for x,y in zip(a["observed"],b["observed"],strict=True):
                    same(x,y,"id stock capacity mode job result")
    for i,bits in enumerate((32,33)):
        s,t,p,h,e,z,a,g,d,b=[load(n)[i] for n in ("order","timing","choices","synthesis","boundary",
                                          "short","damage","pairs","depth","triples")]
        old,was,ops,edges,prior=[load(n,OLD)[i] for n in ("full","timing","structure","edges","pairs")]
        budget=729 if bits==32 else 786
        fixed=budget+(53 if bits==32 else 56)
        ready=s["walk_done"]+fixed-10
        need(ready==t["cuts"]["recovery_arm"] and ready+9<2048,"deadline")
        same(s,old,"counts blocks positions holes owner_checks ticks packets physical")
        same(t["cuts"],was["cuts"],"identical_prefix stock at_last_edge writes")
        need(len(s["paths"])==len(image[i])==16 and h["lanes"]==1,"contract")
        for x,y in zip(t["trials"],was["trials"],strict=True):
            same(x,y,"id stock capacity mode job result route")
            need(x["armed"]==ready and x["reply"]==ready+9,"integrated")
        need(h["bytes"]==192 and h["rom"]=={"SIZE":16,"WIDTH":96,"RD_PORTS":1,"WR_PORTS":0},"storage")
        need(a["clean"]==32 and a["rejected"]==1536 and a["wrong_releases"]==0,"inject")
        need(z["upper_refused"]==ready-2 and not z["upper_drain"] and z["lower_ready"]==ready-1,"underclock")
        need(d["loads"]==2*d["groups"]+10 and d["resets"]==8,"seek restart")
        cases=e["trials"]
        for x,y in zip(cases[:len(edges["trials"])],edges["trials"],strict=True):
            same(x,y,"id live test")
        need(all(v["decision"]==ready-1+v["live"] for v in cases),"decision")
        need(any(v["id"]==z["id"] and v["live"] for v in cases),"real slow word")
        if bits==33:
            for k in (6676544427,6986427163):
                need(all(not x["live"] for x in cases if x["id"]==k),"wide")
            gaps=load("gaps")
            need(sum(x["count"] for x in gaps)==11776 and all(x["failed_tick"]==ready-1
                     and not x["writes"] and not x["strobes"] for x in gaps),"reserved")
        for x,y in zip(g["pairs"],prior["pairs"],strict=True):
            same(x,y,"ids replies holds writes public_differences")
        options=[dict(bytes=96*(r["groups"]-1),peak=r["peak"],groups=r["groups"],
                      reply=r["peak"]+r["groups"]+fixed) for r in p["options"]]
        need(options[0]["reply"]>=2048 and options[1]["reply"]==ready+9,"option")
        rows=[]
        for k,(x,y,record,marks,trace) in enumerate(zip(s["paths"],old["paths"],image[i],
                                                       p["options"][1]["limits"],b,strict=True)):
            same(x,y,"path first last live")
            need(record==[[v,m] for _,m,v in marks[:2]],"thresholds")
            need(trace["route"]==k and trace["public"]==0 and all(trace["different"]),"same door")
            need(sum(x["runs"])==y["active"] and max(x["runs"])+3==x["active"],"work")
            need([q["work"] for q in trace["examples"]]==x["runs"],"replay")
            need(all(q["reply"]==ready+9 for q in trace["examples"]),"reply")
            upper=[x["first"],*(x["first"]+n for n,_ in record),x["last"]+1]
            need(all(upper[j]<=q["id"]<upper[j+1] for j,q in enumerate(trace["examples"])),"range")
            rows.append(dict(ids=upper,guide=record,measure=trace["examples"],old=y["active"],
                             samples=trace["points"],diff=trace["different"]))
        out.append(dict(bits=bits,rows=rows,ready=ready,reply=ready+9,prior=was["trials"][0]["reply"],
                        scan=s["walk_done"],replay=budget,bytes=h["bytes"],cost=sum(h["operations"].values()),
                        before=sum(ops["operations"].values()),short=z,options=options,
                        trials=len(cases),cases=sum(v["samples"] for v in g["pairs"]),damage=a))
    return out


if __name__=="__main__":
    payload=json.dumps(data(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@DATA@")==1,"binding")
    out=source.replace("@DATA@",payload)
    p=HERE/"Pocket-Guide.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as f:f.write(out)
    else:need(p.read_text(encoding="utf8")==out,"stale viewer")
    print("PASS 16 original routes per format, guide rows, 96 expanded segments, costs and timing")
