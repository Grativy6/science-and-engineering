"""Finite audit of authorization, scheduling and crash recovery."""
from collections import defaultdict, deque
from itertools import product
from journal import (HERE,ORDER,Command,Change,Image,atomic,decide,update,
                     enrollment,rom,need,transitions)


def expected(code,c):
    # Relational oracle using explicit text histories, independent of ROM indices.
    path,status=ORDER[code//3],code%3
    def label(k): return ORDER[k] if k>=0 else None
    target=label(c.advance)
    if c.stop:
        return (path,2,0) if status==1 else None
    if target and target[:-1]==path:
        return target,0,0
    if status==0 and path==label(c.grant):
        return path,1,0
    if status==1:
        hits=[i+1 for i,k in enumerate((c.left,c.right)) if label(k)==path]
        if hits:return path,2,min(hits)
    return None


def arbitration():
    total=wins=0
    seen=set()
    for x in range(27):
        for values in product((0,1),range(-1,9),range(-1,9),range(-1,9),range(-1,9)):
            c=Command(*values)
            y=decide(x,c)
            got=None if y is None else (ORDER[y.new//3],y.new%3,y.winner)
            need(got==expected(x,c),"arbitration")
            if y:
                wins+=int(y.winner!=0)
                seen.add(y)
            total+=1
    need(len(seen)==60 and seen==set(transitions()),"transition coverage")
    print("PASS",total,"command combinations,",wins,"would select one lane,",len(seen),"distinct updates")


def recovery():
    count=0
    for d in transitions():
        for b in (False,True):
            image=Image(255,d.old,0) if b else Image(d.old,255,255)
            for raw in range(256):
                # For every partially programmed payload the old selector still wins.
                p,e=update(image,d,"data",raw)
                need(p.read()==d.old and not e,"torn data")
                out,e=update(image,d,"selector",raw)
                need(out.read()==(d.old if (raw==0)==b else d.new) and not e,"torn selector")
                count+=2
            for when in ("before","readback","verify","permit","stop","complete"):
                out,e=update(image,d,when)
                want=d.old if when in ("before","readback") else d.new
                need(out.read()==want and e==(d.winner if when=="complete" else 0),"cut")
        for when in ("before","old","new","verify","permit","stop","complete"):
            code,e=atomic(d.old,d,when)
            need(code==(d.old if when in ("before","old") else d.new),"word")
            need(e==(d.winner if when=="complete" else 0),"effect ordering")
    need(count==61440,"sample count")
    print("PASS",count,"arbitrary-byte tear cases and 120 interrupted atomic endpoints")


def monitor():
    # Project the entire run onto the current record. A learned child cannot
    # be an earlier ancestor. Old grants can therefore be dropped on adoption.
    edges=defaultdict(list)
    for d in transitions():edges[d.old].append(d)
    q=deque([(0,0,0)])
    seen=set(q)
    edges_visited=0
    while q:
        code,issued,lit=q.popleft()
        need(len(seen)<=36 and 0<=lit<=issued<=1,"grant invariant")
        need(issued==int(code%3!=0) and (not lit or code%3==2),"monitor")
        for d in edges[code]:
            # Interrupted events recover an endpoint without a start. A full
            # completion may also give a single live edge on a claim.
            for new,lane in set([(code,0),(d.new,0),(d.new,d.winner)]):
                if (new//3)!=(code//3):
                    need(ORDER[new//3][:-1]==ORDER[code//3] and new%3==0,"lineage")
                    child=new,0,0
                else:
                    child=(new,issued+int(code%3==0 and new%3==1),lit+int(lane!=0))
                need(0<=child[2]<=child[1]<=1,"second use")
                if child not in seen:
                    seen.add(child);q.append(child)
                edges_visited+=1
    need(len(seen)==36,"coverage")
    print("PASS",len(seen),"reachable monitor states,",edges_visited,"transition outcomes after merging identical endpoints")


def twins():
    x=3*ORDER.index("AB")+1
    y=3*ORDER.index("BA")+1
    ask=Command(left=4,right=5)
    need(decide(x,ask).winner==1 and decide(y,ask).winner==2,"twins")
    need(decide(x,Command(left=5)) is None,"sibling")
    dup=Command(left=4,right=4)
    db=Image(x,255,255)
    won,e=update(db,decide(x,dup))
    need(e==1 and decide(won.read(),dup) is None,"duplicate")
    before,e=update(db,decide(x,dup),"permit")
    need(before==won and not e,"indistinguishable")
    copies=[update(db,decide(db.read(),dup))[1] for _ in range(2)]
    need(copies==[1,1],"separate gates")
    # Negative control. A single arbitrarily torn in-place update can give
    # the sibling a grant that no one issued. No change to weights is needed.
    need(decide(y,Command(right=5)).winner==2 and y not in (x,x+1),"single byte negative")
    print("PASS same bytes before and after light. Independent cloned journals give two starts.")
    print("Unsafe in-place tear:",x,"->",x+1,"can become",y,"and arm BA.")


if __name__=="__main__":
    ids,_=enrollment()
    need(rom(ids)==(HERE/"roster.svh").read_text(encoding="ascii"),"release mapping")
    arbitration()
    recovery()
    monitor()
    twins()
