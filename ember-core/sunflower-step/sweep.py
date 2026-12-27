"""Finite schedule curve. Same public predicates and limits as the reference."""
from collections import Counter
from itertools import product
from phases import all_groups,oracle,gap,landings
from sun import json,need,sys


def slow_checks(w,K,f,counts):
    # A separate enumeration of the expensive uncapped-by-one-crate cases.
    p,q=K[0],K[-1]
    choices=[]
    for k in K:
        roof=min(w,max(2*k-1,4*k-2*q+w-1))
        choices.append([(k,a,b) for a in range((-f)%k,roof+1,k) for b in (a,a+k) if b<=roof])
    for rows in product(*choices):
        if min(lo for k,lo,hi in rows) or max(hi for k,lo,hi in rows)!=w:
            continue
        counts["individual"]+=1
        for c in range(1,10):
            counts["checks"]+=1
            a=max(2*(c-1)*k+1-lo for k,lo,hi in rows)
            b=min(2*c*k-hi for k,lo,hi in rows)
            if a<=b:
                counts["accepted"]+=1
                break
            if 2*c*q+1-rows[-1][1]>2*(c+1)*p-rows[0][2]:
                break


def test():
    counts=Counter()
    visits=Counter()
    examples=[]
    for w,mask,K,end in all_groups():
        def step(s):
            return min(end,s+gap(w,K,s,True))
        # D never crosses a possible phase. Fixed points under this
        # stronger bound cannot be skipped by any number of compositions.
        fixed={f for f in range(end) if step(f)==f}
        live,extra=[],[]
        for f in range(end):
            accepted,single,packet=oracle(w,K,f)
            if accepted:
                live.append(f)
                if not single and packet:extra.append(f)
                if not packet:slow_checks(w,K,f,counts)
        need(set(live)<=fixed,"missed phase")
        counts.update(groups=1,positions=end,fixed=len(fixed),accepted_phases=len(live),extra=len(extra))
        # Precompute at most 256 successive applications. A nonzero
        # increment moves by at least one, so convergence is finite.
        advance=[step(s) for s in range(end)]+[end]
        work=list(range(end+1))
        n=0
        while True:
            n+=1
            work=[advance[s] for s in work]
            starts=[]
            s=0
            while s<end:
                f=work[s]
                if f>=end:break
                starts.append(f)
                s=f+1
            need(fixed<=set(starts),"skipped fixed point")
            visits[n]+=len(starts)
            if all(advance[f]==f for f in work):break
            need(n<=end,"bounded growth")
        counts["max_chain"]=max(n,counts["max_chain"])
        for j in range(n+1,261):visits[j]+=len(fixed)
        if K in ([1,5,7],[1,7],[1,2,7],[3,5,7],[2,3,4,5,6,7]) and w in (1,4):
            examples.append(dict(width=w,mask=mask,capacities=K,limit=end,live=live,
                                 workshop=list(landings(w,K,end,1,False)),
                                 tight=list(landings(w,K,end,1,True)),four=list(landings(w,K,end,4,True))))
    need(counts["positions"]==54642 and counts["checks"]==2207,"coverage")
    need(visits[1]==21789 and visits[4]==14701 and visits[260]==counts["fixed"],"visits")
    data=[visits[j] for j in range(1,counts["max_chain"]+1)]
    print("PASS",counts,"first fixed schedule",data.index(counts["fixed"])+1)
    return dict(counts=counts,visits=data,examples=examples)


if __name__=="__main__":
    result=test()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(result,out,indent=1)
