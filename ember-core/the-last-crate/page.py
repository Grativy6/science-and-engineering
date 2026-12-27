"""Cross-check the receipts and bind the one-lane observations to the offline lab."""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
NOW = HERE
PREV = HERE.parent/"shorter-shifts"


def read(test,root=NOW):
    return json.loads((root/"results.json").read_bytes())[test]


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def one(data,bits):
    result=[v for v in data if (v["bits"],v["lanes"])==(bits,1)]
    need(len(result)==1,"width")
    return result[0]


def same(a,b,names):
    for k in names.split():
        need(a[k]==b[k],k)


def outcomes(rows,base):
    fields=[]
    for k,lo,hi in rows:
        for x in sorted({lo,hi}):
            n=base+x
            t=(n+k-1)//k
            c=(t+1)//2
            spare=t*k-n
            mass=150*n+40*t
            charge=(mass+125*c+999)//1000
            fields.append([k,256*t+spare,t,spare,256*c+2*c-t,mass,256*c+charge])
    return [v[0] if len(set(v))==1 else None for v in zip(*fields)]


def bind():
    audit=read("checked-exhaust")
    cuts=read("cuts")
    follow=read("follow")
    prior=read("exhaust",HERE.parent/"skip-ahead")[0]
    same(audit,prior,"phases groups totals by_width examples empty_before_test nonempty_output largest_family_removed")
    need(cuts["pending"]*cuts["stage_ticks"]==cuts["compared_edges"] and
         cuts["stage_ticks"]==audit["ticks"] and cuts["accepted"]==audit["totals"]["emitted"],"restart")
    need(len(cuts["late"])==audit["late_veto"]==len(follow)-1==4,"late veto count")
    builds=[]
    for bits in [32,33]:
        stream,boot,cost,edges,twins=[one(read("final-"+k),bits) for k in ("streams","boots","cost","edges","twins")]
        old,base,prev=[one(read(k,PREV),bits) for k in ("checked-streams","boots","cost")]
        if bits==33:
            need(old==stream and base==boot,"changed control")
        same(old,stream,"blocks positions tray_batches largest owner_checks holes prefix_groups largest_batch prefix_checks omitted_phases physical counts")
        need(old["ticks"][:-1]==stream["ticks"][:-1],"earlier sections")
        saved=old["ticks"][-1]-stream["ticks"][-1]
        need(saved==(prior["ticks"]-audit["ticks"] if bits==32 else 0),"tail reduction")
        ready=stream["walk_done"]+420+(43 if bits==32 else 46)
        need(ready+9<500000 and ready+saved==base["cuts"]["recovery_arm"],"deadline")
        for a,b in zip(boot["trials"],base["trials"],strict=True):
            same(a,b,"case id job mode stock capacity result")
            need(a["armed"]==ready and a["reply"]==ready+9,"reply")
        same(boot["cuts"],base["cuts"],"identical_prefix at_last_edge stock writes")
        need(boot["cuts"]["recovery_arm"]==ready and boot["cuts"]["fault_tick"]==ready-1,"recovery")
        for k,field in (("edges","trials"),("twins","observed")):
            fresh=edges if k=="edges" else twins
            for a,b in zip(fresh[field],read(k,PREV)[bits-32][field],strict=True):
                if k=="edges":
                    same(a,b,"test id live")
                    need(a["decision"]==ready-1+a["live"],"edge")
                else:
                    same(a,b,"id job mode stock capacity result")
                    need(a["armed"]==ready and a["reply"]==ready+9,"twin")
        builds.append(dict(bits=bits,ready=ready,reply=ready+9,saved=saved,
                           before=ready+saved,stage=stream["ticks"][-1],prior=old["ticks"][-1],
                           ops=sum(cost["operations"].values()),previous=sum(prev["operations"].values()),
                           depth=cost["crate_depth"],beforeDepth=cost["prior_depth"]))
    for i,v in enumerate(follow):
        need(v["ready"]==builds[0]["ready"],"follow timing")
        need([outcomes(v["rows"],b) for b in range(1,9)]==v["questions"],"tray arithmetic")
        if i<4:
            late=cuts["late"][i]
            need(v["rows"]==late["rows"] and late["count"]==2,"trace match")
            v["edge"]=late["edge"]
        need(v["mode"]==[4,3,4,4,8][i],"format order")
    return dict(builds=builds,cases=follow,cuts=cuts["pending"],checked=cuts["compared_edges"])


if __name__=="__main__":
    payload=json.dumps(bind(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@STATE@")==1,"one binding")
    page=source.replace("@STATE@",payload)
    file=HERE/"The-Last-Crate.html"
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as out:
            out.write(page)
    else:
        need(file.read_text(encoding="utf8")==page,"stale page")
    print("PASS two one-lane builds, interval streams, cold boots, restart sweep, owners and 280 direct recipe checks")
