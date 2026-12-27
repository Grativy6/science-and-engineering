"""Check all previous labels and bind the synthetic bench to the offline page."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
CURRENT=HERE
BASE=HERE.parent/"room-to-spare"


def read(name,root=CURRENT):
    return json.loads((root/"results.json").read_bytes())[name]


def need(ok,where):
    if not ok:
        raise ValueError(where)


def same(a,b,keys):
    for key in keys.split():
        need(a[key]==b[key],key)


def bind():
    builds=[]
    crates=read("oracle")
    bound=read("thresholds")
    for i,bits in enumerate((32,33)):
        boot,walk,cost,tests=[read(k)[i] for k in ("boots","streams","cost","edges")]
        prev,prior,oldnet,edges=[read(k,BASE)[i] for k in ("boots","streams-1","cost","final-edges")]
        need(all(v["bits"]==bits and v["lanes"]==1 for v in (boot,walk,cost,tests)),"lane")
        same(walk,prior,"blocks positions counts owner_checks holes")
        need(walk["ticks"][:7]==prior["ticks"][:7],"prefix")
        if bits==33:
            same(walk,prior,"ticks physical ends prefix_groups")
            need(boot==prev and cost["operations"]==oldnet["operations"],"control")
        else:
            family={v["tag"]:v for v in walk["packets"]}
            need(family[15]["valid"]==walk["counts"][7]==50870 and family[15]["groups"]==15521,"narrow")
            need(family[14]["valid"]==bound["retained"] and family[14]["groups"]==bound["accepted_groups"],"crate families")
            need(walk["counts"][8]==crates["totals"]["emitted"] and walk["ticks"][8]==crates["ticks"],"oracle")
            need(crates["visited"]==bound["visited"] and crates["totals"]["quick"]==bound["tested"],"phase count")
            need(prior["ticks"][7]-walk["ticks"][7]==50870 and
                 prior["ticks"][8]-walk["ticks"][8]==bound["tested"]+bound["mask_skip"]+bound["jumped"]+720,"savings")
        ready=boot["cuts"]["recovery_arm"]
        need(ready==walk["walk_done"]+7424+(43 if bits==32 else 46) and ready+9<150000,"deadline")
        same(boot["cuts"],prev["cuts"],"at_last_edge writes stock identical_prefix")
        for a,b in zip(boot["trials"],prev["trials"],strict=True):
            same(a,b,"case id mode stock capacity job result")
            need(a["armed"]==ready and a["reply"]==ready+9,"reply")
        old_tests={v["test"]:v for v in edges["trials"]}
        for v in tests["trials"]:
            if v["test"] in old_tests:
                same(v,old_tests.pop(v["test"]),"id live")
            need(v["decision"]-v["live"]==ready-1,"failure edge")
        need(not old_tests,"old cases")
        builds.append(dict(bits=bits,previous=prev["cuts"]["recovery_arm"],ready=ready,reply=ready+9,
                     operations=sum(cost["operations"].values()),prior_ops=sum(oldnet["operations"].values()),
                     before=prior["ticks"],after=walk["ticks"]))
    history,old=read("continuity"),read("continuity",BASE)
    for x,y in zip(history["movement"],old["movement"],strict=True):
        same(x,y,"key rows mode questions")
        need(x["ready"]==builds[0]["ready"],"motion")
    for x,y in zip(history["mirrors"],old["mirrors"],strict=True):
        for a,b in zip(x["observed"],y["observed"],strict=True):
            same(a,b,"id job mode stock capacity result")
            need(a["armed"]==builds[x["bits"]-32]["ready"],"mirror")
    gate=read("receipts")
    cases={v["test"]:v for v in gate["trials"]}
    need(len(cases)==28 and gate["state_bits"]==2 and gate["transitions"]==524288,"coverage")
    need(sum(gate["operations"].values())==33,"guard cells")
    same(cases["current"],cases["stale marked live"],"word visible request names_only tick")
    need(cases["current"]["word"]==3 and cases["bus"]["names_only"] and not cases["bus"]["request"],"identity")
    need(all(not cases[f"veto {i}"]["visible"] for i in range(1,9)),"veto")
    need(cases["history holds"]["word"]==65535,"hold")
    return dict(builds=builds,rows=gate["trials"])


if __name__=="__main__":
    payload=json.dumps(bind(),separators=(",",":"))
    source=(HERE/"player.html.in").read_text(encoding="utf8")
    need(source.count("@STATE@")==1,"data slot")
    text=source.replace("@STATE@",payload)
    out=HERE/"The-Short-List.html"
    if sys.argv[1:]==["--write"]:
        with out.open("x",encoding="utf8",newline="\n") as dest:
            dest.write(text)
    else:
        need(text==out.read_text(encoding="utf8"),"stale viewer")
    print("PASS one-lane clocks, prior owners, compact arithmetic, general control and 28 receipt scenarios")
