"""Compare all packet members in their old order and direct compact footprint."""
from harvest import old,compiled,Path,need,sys,json,tempfile,REPLAY

def scan(tmp):
    unit=compiled(tmp,"inspect","check.cpp")
    r=json.loads(old.run(tmp,unit))
    need(r["bits"]==32 and r["walk_done"]==1+sum(r["ticks"]),"count")
    need(sum(r["counts"])==r["blocks"]==790311 and r["positions"]==4201456087,"shape")
    p={v["tag"]:v for v in r["packets"]}
    need(r["largest_batch"]==REPLAY and sum(v["groups"] for v in p.values())==r["prefix_groups"],"packet count")
    for tag,kind in ((9,3),(10,4),(12,5),(15,7)):
        need(p[tag]["valid"]==r["counts"][kind],"lost address")
    r["lanes"]=1
    print("PASS",r["walk_done"],r["ticks"],r["counts"],flush=True)
    return r

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="mirror-stream-") as d:
        result=scan(Path(d))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
