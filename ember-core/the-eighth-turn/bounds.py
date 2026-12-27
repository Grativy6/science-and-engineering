"""Exact conditional bounds for repartitioning today's scan work."""
import json
from pathlib import Path
import sys


def need(ok, why):
    if not ok:
        raise ValueError(why)


def check(s,b):
    n=s["bits"]
    ready=b["trials"][0]["armed"]
    extra=b["trials"][0]["reply"]-s["walk_done"]+1
    need(extra==1+1368+(43 if n==32 else 46)+9,"fixed charge")
    work=sum(r["active"] for r in s["paths"])
    need(work==sum(s["ticks"]),"work")
    need(ready==max(r["active"] for r in s["paths"])+extra-9,"current clock")
    capacity=4095-extra
    minimum=(work+capacity-1)//capacity
    rows=[]
    for routes in range(1,33):
        # Existence in the relaxed model: r routes get q+1 and the rest q.
        q,r=divmod(work,routes)
        witness=[q+1]*r+[q]*(routes-r)
        need(sum(witness)==work and max(witness)-min(witness)<=1,"construction")
        largest=max(witness)
        need((largest-1)*routes<work<=largest*routes,"sharp relaxed bound")
        need((extra+largest<4096)==(routes>=minimum),"strict deadline")
        rows.append(dict(routes=routes,reply=extra+largest,count_large=r,
                         small=q,room=routes*capacity-work))
    need(minimum==(20 if n==32 else 17) and rows[minimum-1]["count_large"]==0,"unexpected split")
    print("PASS",n,work,extra,capacity,minimum,rows[15],rows[minimum-1],flush=True)
    return dict(bits=n,work=work,fixed=extra,capacity=capacity,minimum=minimum,rows=rows)


if __name__=="__main__":
    streams,boots=[json.loads(Path(p).read_bytes()) for p in sys.argv[1:3]]
    out=[check(s,b) for s,b in zip(streams,boots,strict=True)]
    if len(sys.argv)==4:
        with Path(sys.argv[3]).open("x",encoding="utf8") as f:
            json.dump(out,f,indent=1)
