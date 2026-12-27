"""Exhaust both private routes from independent resets in reference order."""
from lane import build,old,need,json,both,prefix,REPLAY


def scan(tmp,bits):
    exe=build(tmp,bits,"inspect","check.cpp")
    out=json.loads(old.run(tmp,exe))
    need(out["bits"]==bits and out["split"]==prefix(bits)["split"],"wrong partition")
    need(sum(out["counts"])==out["blocks"]==(790311 if bits==32 else 1304749),"coverage")
    need(out["largest_batch"]<=REPLAY and sum(v["groups"] for v in out["packets"])==out["prefix_groups"],"packet total")
    for i,ticks in enumerate((out["ticks"][:6],out["ticks"][6:])):
        need(sum(ticks)+out["pad"][i]+1==out["walk_done"],"missing tick")
    print("PASS",bits,out["ticks"],out["pad"],out["walk_done"],out["split"],out["first_high"],flush=True)
    return dict(out,lanes=1)


if __name__=="__main__":
    both(scan)
