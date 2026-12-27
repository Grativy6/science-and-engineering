"""Expand each packet with the test clock stopped and compare with the old generator."""
from assemble_list import Path,compiled,old,need,sys,json,tempfile,REPLAY


def scan(tmp,bits):
    unit=compiled(tmp,bits,1,"inspect","check.cpp")
    r=json.loads(old.run(tmp,unit))
    need(r["bits"]==bits and r["walk_done"]==1+sum(r["ticks"]),"edge total")
    need(sum(r["counts"])==r["blocks"]==(790311 if bits==32 else 1304749),"count")
    p={v["tag"]:v for v in r["packets"]}
    need(r["largest_batch"]==REPLAY and p[12]["valid"]==r["counts"][5],"phase coverage")
    need(p[13]["valid"]>0 and p[14]["valid"]==46672 and p[15]["valid"]==50870 if bits==32 else
         p[14]["valid"]==239531 and p[13]["valid"]==0,"second optimization")
    need(r["ticks"][5]==924+(19735 if bits==32 else 19233),"endpoint schedule")
    need(sum(v["groups"] for v in p.values())==r["prefix_groups"],"groups")
    if bits==32:
        need(r["ticks"][7:]==[15522,43499],"schedule")
    r["lanes"]=1
    print("PASS",bits,r["walk_done"],r["ticks"],r["counts"],flush=True)
    return r


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="list-scan-") as td:
        data=[scan(Path(td)/str(b),b) for b in (32,33)]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
