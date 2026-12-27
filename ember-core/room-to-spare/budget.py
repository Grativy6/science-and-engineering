"""Exact endpoint sums, rectangular replay cost, and a bounded schedule search."""
from math import lcm
from collections import Counter
import json, sys


def need(x, reason):
    if not x:
        raise ArithmeticError(reason)


def make_families():
    for m in range(1,7):
        full=lcm(*range(m,8))
        for L in range(2*m,full+1,m):
            ks=[k for k in range(m,8) if L%k==0]
            if lcm(*ks)==L:
                yield m,L,254+m-(L if L!=full else 0),ks


def bands(family, bits, budget):
    m,L,T,ks=family
    last=min(T,255)
    a=1
    while a<=last:
        shift=(min(L,T+1-a)-1).bit_length()
        b=min(last,a+(budget>>shift)-1)
        special=bits==32 and m==1 and L%7==0 and L!=420
        if special and a<=6:
            b=min(b,6)
        end=min(T,L-1+b)
        yield a,b,shift,end,(special and a>6)
        a=b+1


def sweep(families,bits):
    # A stride of at least two makes every odd budget use the preceding
    # even budget's rectangles. Enumerate even and odd explicitly anyway.
    best=None
    rows=[]
    for limit in range(729,8192):
        ticks=sum(e-a+1 for fam in families for a,b,h,e,f in bands(fam,bits,limit))
        score=ticks+limit
        if best is None or score<best[0]:
            best=(score,limit,ticks)
        if limit in (729,1024,1536,2048,3072,4096,5120,6144,7168,7424,7680,8191):
            rows.append([limit,ticks,score])
    return dict(best=best,choices=rows,tried=8192-729)


def count(bits, fam, budget, stat):
    m,L,T,ks=fam
    def hit(n):
        return any(n%k==0 for k in ks)
    def before(n):
        return sum((n+k-1)//k for k in ks)
    width=1
    for a,b,h,last,trim in bands(fam,bits,budget):
        need(a==width and (b-a+1)<<h<=budget,"layout")
        width=b+1
        N=F=P=Q=0
        weight=0
        for g in range(a,last+1):
            stat["ticks"]+=1
            for f,s in ((g-a,1),(g-b-1,-1)):
                if 0<=f<L and hit(f):
                    c=before(f)
                    N+=s
                    F+=s*f
                    P+=s*c
                    Q+=s*f*c
            end=before(g+1)
            if trim and g%7:
                add=(256-g)*end if g<=b else 0
            elif hit(g):
                add=(256-g)*(end*N-P)+end*F-Q
            else:
                add=0
            need(add>=0,"negative increment")
            weight+=add
        # Independent width-first sum. Count literal residues of every owner.
        ref=0
        for w in range(a,b+1):
            possible=min(L,T-w+1)
            need(1<=possible<=1<<h,"height")
            residues=[Counter((-x)%k for x in range(w+1)) for k in ks]
            for f in range(possible):
                stat["phases"]+=1
                if not hit(f) or not hit(f+w):
                    continue
                if bits==32 and m==1 and L%7==0 and L!=420 and w>6 and f!=0 and (f+w)%7:
                    continue
                ref+=(256-w)*sum(r[f%k] for k,r in zip(ks,residues))
                stat["kept"]+=1
        need(weight==ref,(bits,m,L,a,b,ref,weight))
        stat["positions"]+=ref
        stat["bands"]+=1
        stat["nonempty"]+=int(weight>0)
        stat["max_weight"]=max(stat["max_weight"],weight)
        stat["max_rectangle"]=max(stat["max_rectangle"],(b-a+1)<<h)
    need(width==min(T,255)+1,"tail")


def experiment():
    families=list(make_families())
    need(len(families)==60 and all(f[2]>0 for f in families),"periods")
    data=[]
    for bits in (32,33):
        result=sweep(families,bits)
        score,limit,ticks=result["best"]
        stats=Counter()
        for fam in families:
            count(bits,fam,limit,stats)
        need(stats["ticks"]==ticks and stats["phases"]==470183 and
             stats["kept"]==(191545 if bits==32 else 247204),"enumeration")
        need(stats["positions"]==(3341834222 if bits==32 else 4547463040),"spare extent")
        before_extra=(467838-146256 if bits==32 else 496043-136986)+924+score-420
        print("PASS",bits,result["best"],before_extra,stats,flush=True)
        data.append(dict(bits=bits,stats=stats,standalone=before_extra,**result))
    return data


if __name__=="__main__":
    data=experiment()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
