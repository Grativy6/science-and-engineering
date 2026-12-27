"""Derive one memory-map boundary per build, using the original scalar definitions."""
from functools import lru_cache
from math import lcm
import sys,json


def ceil(n,k):
    return (n+k-1)//k


@lru_cache(None)
def prefix(bits):
    if bits not in (32,33):
        raise ValueError("address width")
    compact=bits==32
    simple=sum(3*7*(w+1)*(256-w) for w in range(1,256))
    mass=aligned=spare=0
    for mask in range(1,128):
        active=[i+1 for i in range(7) if mask>>i&1]
        if len(active)<2:
            continue
        q=active[-1]
        n=len(active)
        period=lcm(*active)
        if not compact:
            mass+=n*256*256
            aligned+=n*ceil(255,q)*period*256
            continue
        for y in range(256):
            grams=150*y+40*ceil(y,q)
            vals=[]
            for k in active:
                qty=ceil(grams,150*k+40)
                x=(grams-40*qty)//150
                if not 0<=x<=255 or 150*x+40*ceil(x,k)!=grams:
                    break
                vals.append(x)
            if len(vals)==n and max(vals)>min(vals):
                mass+=n*(256-max(vals)+min(vals))
        for t in range(1,ceil(255,q)+1):
            for f in range(period):
                stock=[k*t-f%k for k in active]
                a,b=min(stock),max(stock)
                if a<b<=255:
                    aligned+=n*(256-b+a)
    for m in range(1,7):
        full=lcm(*range(m,8))
        for period in range(m*2,full+1,m):
            ks=[k for k in range(m,8) if period%k==0]
            if lcm(*ks)!=period:
                continue
            for w in range(1,256):
                end=min(period,255-w+m-(period if period!=full else 0))
                for f in range(end):
                    if compact and m==1 and w>6 and period%7==0 and period!=420 and f and (w+f)%7:
                        continue
                    if any(f%k==0 for k in ks) and any((f+w)%k==0 for k in ks):
                        slots=sum((f+w)//k-(f-1)//k for k in ks)
                        spare+=slots*(256-w)
    return dict(simple=simple,mass=mass,aligned=aligned,spare=spare,
                split=1+simple+mass+aligned+spare)


if __name__=="__main__":
    report=[dict(bits=b,**prefix(b)) for b in (32,33)]
    print(report,flush=True)
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(report,out,indent=1)
