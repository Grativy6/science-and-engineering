"""Full one-lane benchmark for exact-height packing with the four-step tail."""
from exact import compiled, sources, load_test, old, need, sys, json, Path, tempfile


def check(tmp):
    unit=compiled(tmp/"scan","exact","inspect","check.cpp")
    r=json.loads(old.run(tmp/"scan",unit))
    need(r["walk_done"]==1+sum(r["ticks"]) and r["blocks"]==sum(r["counts"])==1304749,"schedule")
    tags={v["tag"]:v for v in r["packets"]}
    need(tags[15]["valid"]==424719 and tags[12]["valid"]==247204 and tags[14]["valid"]==255289,"full grouping")
    need(tags[15]["groups"]==154 and r["ticks"][5]==924+17569 and r["largest_batch"]<=7424,"prediction")
    print("PASS full order",r["walk_done"],r["ticks"],tags[15],flush=True)
    boot=load_test("boots")
    boot.compiled=compiled
    start=boot.boot(tmp/"cold","exact")
    need(start["cuts"]["recovery_arm"]==r["walk_done"]+7424+46==64815,"full boot")
    cost=load_test("cost")
    cost.sources=sources
    structure=cost.check(tmp/"cost","exact")
    return dict(style="exact",scan=dict(r,lanes=1),start=start,cost=structure)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="dense-") as d:
        result=check(Path(d))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(result,out,indent=1)
