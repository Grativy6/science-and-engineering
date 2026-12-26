"""Reachability and observational quotient for the idle word.

Observe only which lamp, if any, starts in a completed service turn.
See design.md for the separating continuations and the state lower bound.
"""
from collections import deque,Counter
from household import LIMIT,GRANT,REVOKE,REPLACE,decide,decode,record


def require(p,why):
    if not p:raise ArithmeticError(why)


def reach():
    seen={0}
    q=deque([0])
    while q:
        w=q.popleft()
        c,v,t=decode(w)
        # Any multi-offer winner has the same successor as its lone request.
        # Suppressing a start after commitment does not change that successor.
        moves=[decide(w,0,REPLACE)]
        for i,d in enumerate(c):
            p=i+8 if v and i<2 else i
            if d==0:moves.append(decide(w,0,GRANT,p))
            if d==1:moves.extend([decide(w,0,REVOKE,p),decide(w,1<<p)])
        for x,_ in moves:
            if x not in seen:
                q.append(x)
                seen.add(x)
    return seen


def future_order(c,v,t):
    # Keep even an exhausted seat 0 until the one possible handoff.
    return tuple(i for j in range(4) for i in [(t+j)%4]
                 if (v==0 and i==0) or c[2*i:2*i+2]!=(2,2))


def key(w):
    c,v,t=decode(w)
    seq=future_order(c,v,t)
    return c,v,seq[0] if seq else None


def separate(a,b):
    # Same cells and revision. Make the two different first potential seats
    # ready without issuing any intervening service command.
    c,v,i=key(a)
    j=key(b)[2]
    require(i!=j and i is not None and j is not None,"different priority")
    a,b=(decide(w,0,REPLACE).word for w in (a,b))
    mask=0
    for seat in (i,j):
        d=decode(a)[0]
        lane=2*seat+int(d[2*seat]==2)
        p=lane+8 if seat==0 else lane
        mask |= 1<<p
        a,b=(decide(w,0,GRANT,p).word for w in (a,b))
    a,x=decide(a,mask)
    b,y=decide(b,mask)
    require(x!=y and min(x,y)>=0,"different winners")
    # Regardless of color, the same next request distinguishes the lamp traces.
    require(decide(a,1<<x).winner==-1 and decide(b,1<<x).winner==x,"lamp trace")


def audit():
    seen=reach()
    formula=set()
    buckets=Counter()
    groups={}
    for w in range(LIMIT):
        c,v,t=decode(w)
        if t==0 or (v==1 and t==1) or 2 in c[2*t-2:2*t]:
            formula.add(w)
        if w not in seen:continue
        buckets[v,t]+=1
        groups.setdefault((c,v),[]).append(w)
    require(seen==formula and len(seen)==37908,"BFS vs closed form")
    require(len(groups)==2*3**8,"all grant records")
    reps={}
    pairs=merged=0
    for group in groups.values():
        for a in group:
            k=key(a)
            if k in reps:
                b=reps[k]
                require(future_order(*decode(a))==future_order(*decode(b)),"order")
                # Panel updates only remove potential seats. Compare the actual
                # successors for every target at each compressed collision.
                for cmd in (GRANT,REVOKE,REPLACE):
                    for p in range(10 if cmd!=REPLACE else 1):
                        require(key(decide(a,0,cmd,p).word)==key(decide(b,0,cmd,p).word),"panel successor")
                merged+=1
            else:reps[k]=a
            for b in group:
                if b<a and key(b)!=k:
                    separate(a,b)
                    pairs+=1
    require(len(reps)==34426 and merged==3482,"quotient")
    print("Reachable cursor buckets by revision",[[buckets[v,t] for t in range(4)] for v in range(2)])
    print("PASS",len(seen),"reachable",len(reps),"behavior classes",merged,"redundant words")
    print("PASS",pairs,"distinct-turn pairs separated by explicit lamp suffixes")
    print("Required idle bits under exact behavior:",(len(reps)-1).bit_length())


if __name__=="__main__":
    audit()
