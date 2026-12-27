"""Independent finite checks for mass gaps, alignment sums and narrow shapes."""
from math import lcm
from collections import Counter
import json,sys


def need(ok,case):
    if not ok:
        raise ArithmeticError(case)


def triangle(n):
    return n*(n+1)//2 if n>0 else 0


def ceil(x,d):
    return -(-x//d)


def mass(ks,r):
    p,q=ks[0],ks[-1]
    maps=[{150*n+40*ceil(n,k):n for n in range(256)} for k in ks]
    wanted=set()
    for grams,n in maps[-1].items():
        if all(grams in m for m in maps) and any(m[grams]!=n for m in maps):
            wanted.add(ceil(n,q))
            r["mass_entries"]+=1
    t=1
    while t<=ceil(255,q):
        r["mass_ticks"]+=1
        wanted.discard(t)
        s=t+1
        candidates=[s,ceil(14*p+5,q-p)]
        for k in ks[:-1]:
            step=15*k+4
            d=max(0,ceil((q-k)*s-q+1,step))
            candidates.append(ceil(step*d-k+1,q-k))
        t=max(candidates)
    need(not wanted,("lost mass",ks,wanted))


def alignment(ks,r):
    p,q,L=ks[0],ks[-1],lcm(*ks)
    t=1
    height=1<<(L-1).bit_length()
    while t<=ceil(255,q):
        keep=[k for k in ks if k in (p,q) or (k-p)*t<k-1 or (q-k)*t<q-1]
        regular=len(keep)==2 and t*(q-p)>q-1 and t*q<=255
        batch=1
        if regular:
            batch=min(7424//height,255//q-t+1)
            weight=L*batch*(512-(2*t+batch-2)*(q-p))//2
            r["regular_ticks"]+=1
            r["regular_groups"]+=batch
        else:
            peeled=7 if 7 in keep else 5 if 5 in keep else 0
            rest=[k for k in keep if k!=peeled]
            step=lcm(*rest)
            weight=0
            r["exception_ticks"]+=step
            r["exception_groups"]+=1
            for f in range(step):
                vals=[k*t-f%k for k in rest]
                u,v=min(vals),max(vals)
                if v>255:
                    continue
                if not peeled:
                    weight+=(256-v+u if u<v else 0)
                    continue
                a,b=(t-1)*peeled+1,min(255,t*peeled)
                if a>b:
                    continue
                w=(b-a+1)*(256-v+u)
                w-=triangle(u-a)-triangle(u-b-1)
                w-=triangle(b-v)-triangle(a-1-v)
                if u==v and a<=u<=b:
                    w-=256
                    r["ties"]+=1
                weight+=w
            weight*=L//lcm(*keep)
        actual=0
        for tray in range(t,t+batch):
            for f in range(L):
                ns=[k*tray-f%k for k in ks]
                r["phase_trials"]+=1
                if min(ns)<max(ns)<=255:
                    r["live"]+=1
                    actual+=256-max(ns)+min(ns)
        need(weight==actual,("aligned",ks,t,batch,weight,actual))
        r["align_extent"]+=weight*len(ks)
        t+=batch


def shapes(w,d,seq=(0,)):
    if len(seq)==w+1:
        yield seq
        return
    slope=d if len(seq)==1 else seq[-1]-seq[-2]
    for step in range(min(slope,w-seq[-1])+1):
        yield from shapes(w,d,seq+(seq[-1]+step,))


def walk_code(w,d,index):
    # Ordered subsets of partial sums. After the stop, choosing value a
    # leaves 2^(w-a) continuations. Filter nonconcave paths in place.
    seq=[0]
    for a in range(1,w+1):
        room=1<<(w-a)
        if 0<index<=room:
            index-=1
            seq.append(a)
        elif index>room:
            index-=room
    seq+=([seq[-1]]*(w+1-len(seq)))
    steps=[d]+[b-a for a,b in zip(seq,seq[1:])]
    if all(l>=h for l,h in zip(steps,steps[1:])):
        return tuple(seq)


def rows(w,d,a):
    x0=a[1]
    last=x0 if x0==0 or (w>=2 and a[2]==2*x0) else d
    return [[max(int(i<x),max(v-i*j for j,v in enumerate(a))) for i in range(d+1)]
            for x in range(x0,last+1)]


def narrow(r):
    for d in range(1,7):
        for w in range(1,7):
            seq=list(shapes(w,d))
            need(seq==list(filter(None,(walk_code(w,d,n) for n in range(1<<w)))),("code",w,d))
            sets=[rows(w,d,a) for a in seq]
            n=sum(map(len,sets))
            loss=sum(sum(row) for s in sets for row in s)
            copies=7-d
            r["axes"]+=copies*len(seq)
            r["pairs"]+=copies*len(seq)**2
            for s in sets:
                actual=0
                for x in s:
                    for other in sets:
                        for y in other:
                            counts=[max(0,w+1-a-b) for a,b in zip(x,reversed(y))]
                            r["empty_rows"]+=copies*counts.count(0)
                            actual+=sum(counts)
                            r["narrow_entries"]+=copies
                proposed=n*(len(s)*(d+1)*(w+1)-sum(map(sum,s)))-len(s)*loss
                need(proposed==actual,("shape",w,d,s))
                r["narrow_extent"]+=copies*(256-w)*actual


def verify():
    r=Counter()
    for mask in range(1,128):
        ks=[k for k in range(1,8) if mask & (1<<(k-1))]
        if len(ks)>1:
            mass(ks,r)
            alignment(ks,r)
    narrow(r)
    need(r["mass_entries"]==220 and r["phase_trials"]==424719 and r["live"]==418438,"phase coverage")
    need(r["narrow_entries"]==50870 and r["empty_rows"]==126,"shape coverage")
    print("PASS",r)
    return r


if __name__=="__main__":
    data=verify()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
