"""Cross-check the measured builds against independent ordered traces."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE
OLD=HERE.parent/"the-short-list"


def read(k,root=ROOT):
    return json.loads((root/"results.json").read_bytes())[k]


def need(ok,message):
    if not ok:
        raise ValueError(message)


def same(a,b,fields):
    for k in fields.split():
        need(a[k]==b[k],k)


def bind():
    baseline,start,net,history=[read(k,OLD)[1] for k in ("streams","boots","cost","edges")]
    need(start["cuts"]["recovery_arm"]==146687 and baseline["ticks"][-1]==92778,"baseline")
    extra=read("full-packing")
    groups=read("phases")
    sweep=read("sweep")
    oldcases={x["test"]:x for x in history["trials"]}
    newcases={x["test"] for x in read("depths")["trials"]}
    rows=[]
    for i,style in enumerate(("workshop","tight","four","exact")):
        if i<3:
            r,b,n,e=[read(k)[i] for k in ("streams","boots","cost","edges")]
            need(all(v["style"]==style for v in [r,b,n,e]),"order")
        else:
            r,b,n,e=extra["scan"],extra["start"],extra["cost"],read("depths")
        t=groups[min(i,2)]
        need(all(v["bits"]==33 and v["lanes"]==1 for v in [r,b,n,e]),"format")
        same(r,baseline,"blocks positions counts owner_checks holes")
        need(r["ticks"][-1]==t["ticks"] and r["ticks"][6:8]==baseline["ticks"][6:8],"stage")
        need(t["live"]==13710 and t["fingerprint"]==groups[0]["fingerprint"],"phase trace")
        need(len(t["cuts"])==10 and t["compared"]==10*t["ticks"],"reset")
        if i==0:
            need(54642-t["visits"]==baseline["ticks"][-1]-t["ticks"]==25990,"workshop only")
        else:
            need(t["visits"]==sweep["visits"][0 if i==1 else 3],"predicted visits")
            need(t["ticks"]==768+t["visits"]+sweep["counts"]["checks"],"tail")
        ready=r["walk_done"]+7424+46
        need(ready==b["cuts"]["recovery_arm"] and ready+9<146687,"startup")
        same(b["cuts"],start["cuts"],"writes stock at_last_edge identical_prefix")
        for v,u in zip(b["trials"],start["trials"],strict=True):
            same(v,u,"case id mode stock capacity job result")
            need(v["armed"]==ready and v["reply"]==ready+9,"reply")
        probes={v["test"]:v for v in e["trials"]}
        need(len(probes)==(37 if i==3 else 29) and set(oldcases)<=set(probes)<=newcases,"probe set")
        for key,v in probes.items():
            need(v["decision"]-v["live"]==ready-1,"deadline")
            if key in oldcases:
                same(v,oldcases[key],"id live")
        for trial in groups:
            for side in ("left","right"):
                z=probes[trial["style"]+" "+side]
                need(z["live"] and z["id"]==trial["witness"][side+"_id"],"skip neighbor")
        if i==3:
            need(ready+9<65536 and r["ticks"][4:6]==[154,18493],"16-bit envelope")
            need(probes["packed spare"]["id"]==r["packets"][3]["id"],"updated probe")
            for key,v in probes.items():
                if key.startswith("packed glitch"):
                    need(v["id"]==probes["packed spare"]["id"] and not v["live"],"fault")
        else:
            need(r["ticks"][:6]==baseline["ticks"][:6],"only crate changed")
        rows.append(dict(style=style,ready=ready,reply=ready+9,visits=t["visits"],ticks=t["ticks"],
                         witness=t["witness"],ops=sum(n["operations"].values()),depth=n["new_path"]["skip"],
                         divisions=n["operations"]["$div"]))
    oracle=read("oracle")
    need(oracle["totals"]["emitted"]==baseline["counts"][8]==256160 and oracle["ticks"]==rows[2]["ticks"],"original product")
    need(read("guard")==read("receipts",OLD)["trials"],"guard traces")
    need(4==len(rows) and rows[2]["ready"]-rows[3]["ready"]==6770,"packing")
    example=next(v for v in sweep["examples"] if v["mask"]==81 and v["width"]==1)
    need(example["live"]==[0,14,20,34] and example["four"]==example["live"],"sunflower")
    paired=read("paired")
    need(len(paired)==2 and all(x["edges"]==222694 and x["public_differences"]==0 and
         x["writes"]==1 and x["storage_differences"]>0 and x["owner_differences"]>0 for x in paired),"paired traces")
    need(paired[0]["match_differences"]==0 and paired[1]["match_differences"]>0,"selection control")
    return dict(rows=rows,prior=start["cuts"]["recovery_arm"],base_ops=sum(net["operations"].values()),
                heads=sweep["visits"],example=example,pairs=paired)


if __name__=="__main__":
    payload=json.dumps(bind(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@STATE@")==1,"data marker")
    output=source.replace("@STATE@",payload)
    f=HERE/"Sunflower-Step.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as out:
            out.write(output)
    else:
        need(output==f.read_text(encoding="utf8"),"stale viewer")
    print("PASS clocks, schedules, public traces, restart comparisons, guard, probes and old owners")
