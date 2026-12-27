"""Exhaust spare bands. Compare split weights to independent scalar interval lengths."""
from math import lcm
from collections import Counter
import sys,json
from address8 import layout

def require(ok,msg):
    if not ok:
        raise ArithmeticError(msg)


def check(bits):
    stats=Counter()
    worst={}
    first=0
    for m in range(1,7):
        full=lcm(*range(m,8))
        for L in range(2*m,full+1,m):
            ks=[k for k in range(m,8) if L%k==0]
            if lcm(*ks)!=L:
                continue
            T=254+m-(L if L!=full else 0)
            seven=bits==32 and m==1 and L%7==0 and L!=420
            def hit(x):
                return any(x%k==0 for k in ks)
            def C(x):
                return sum((x+k-1)//k for k in ks)
            def diagonal(a,b):
                value=N=F=P=Q=0
                last=min(T,b+L-1)
                for g in range(a,last+1):
                    for f,sign in ((g-a,1),(g-b-1,-1)):
                        if 0<=f<L and hit(f):
                            c=C(f)
                            N+=sign;F+=sign*f;P+=sign*c;Q+=sign*f*c
                    if seven and a>6 and g%7:
                        value+=(g<=b)*(256-g)*C(g+1)
                    elif hit(g):
                        value+=(256-g)*(C(g+1)*N-P)+C(g+1)*F-Q
                return value,last-a+1
            a=1
            while a<=min(255,T):
                h=min(L,T-a+1)
                b=min(255,T,a+7424//h-1)
                if seven and a<=6:
                    b=min(b,6)
                if h>230:b=min(b,a+15)
                elif h>200:b=min(b,a+31)
                stats["bands"]+=1
                prefix={a-1:0}
                occupied={}
                for w in range(a,b+1):
                    total=0
                    for f in range(min(L,T-w+1)):
                        stats["candidates"]+=1
                        if not hit(f) or not hit(f+w) or (seven and w>6 and f and (f+w)%7):
                            continue
                        n=sum((f+w)//k-(f-1)//k for k in ks)
                        total+=n*(256-w)
                        occupied[w]=f
                        stats["live"]+=1
                    prefix[w]=prefix[w-1]+total
                count,clocks=diagonal(a,b)
                require(count==prefix[b],("band",m,L,a,b))
                stats["positions"]+=count
                stats["front" if m==1 else "spare"]+=clocks
                if m==1:
                    first+=count
                def tree(left,right,elapsed,splits):
                    nonlocal worst
                    if left==right:
                        stats["all_width_bound"]=max(stats["all_width_bound"],elapsed+min(L,T-left+1))
                        if left in occupied:
                            cost=elapsed+occupied[left]+1
                            if cost>stats["latest"]:
                                stats["latest"]=cost
                                worst=dict(m=m,L=L,a=a,b=b,chosen=left,f=occupied[left],cost=cost,steps=splits)
                        return
                    mid=(left+right)//2
                    mass,cycles=diagonal(left,mid)
                    require(mass==prefix[mid]-prefix[left-1],("split",left,mid))
                    stats["splits"]+=1
                    stats["empty_halves"]+=int(mass==0)
                    base=dict(left=left,right=right,mid=mid,weight=mass,edges=cycles)
                    tree(left,mid,elapsed+cycles,splits+[dict(base,go="left")])
                    tree(mid+1,right,elapsed+cycles,splits+[dict(base,go="right")])
                tree(a,b,0,[])
                a=b+1
    cuts=layout()[bits-32]
    require(stats["positions"]-first==cuts[3]-cuts[1],"compiled boundaries")
    require(stats["candidates"]==470183 and stats["live"]==(191545 if bits==32 else 247204),"enumeration")
    require(stats["all_width_bound"]<=1368,"replay budget")
    print("PASS",bits,stats,flush=True)
    return dict(bits=bits,cuts=cuts,stats=stats,worst=worst)

if __name__=="__main__":
    result=[check(b) for b in (32,33)]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
