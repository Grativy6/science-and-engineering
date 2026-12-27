"""Expand each packet with the test clock stopped and compare with the old generator."""
from sun import compiled,old,need,json,suite,REPLAY


def scan(tmp,style):
    bits=33
    unit=compiled(tmp,style,"inspect","check.cpp")
    r=json.loads(old.run(tmp,unit))
    need(r["bits"]==bits and r["walk_done"]==1+sum(r["ticks"]),"edge total")
    need(sum(r["counts"])==r["blocks"]==1304749,"count")
    p={v["tag"]:v for v in r["packets"]}
    need(r["largest_batch"]==REPLAY and p[12]["valid"]==r["counts"][5],"phase coverage")
    need(p[14]["valid"]==(239531 if style=="workshop" else 255289),"grouped cases")
    need(r["ticks"][5]==20157,"endpoint schedule")
    need(sum(v["groups"] for v in p.values())==r["prefix_groups"],"groups")
    r["lanes"]=1
    print("PASS",bits,r["walk_done"],r["ticks"],r["counts"],flush=True)
    return r


if __name__=="__main__":
    suite(scan)
