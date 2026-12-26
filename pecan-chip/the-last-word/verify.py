"""Finite checks of the one-dock contract and its declared failure boundaries."""
from itertools import permutations,product
from collections import deque
from dock import Image,HOME,BLANK,active,unpack,ASK,RENEW,relocate
from transfer import check as signatures,need

RIVER=active(1,unpack(HOME[1]),0)


def ask(s,p,g,cut="complete"):
    return s.transact(p,g,1,ASK,offer=RIVER,cut=cut)


def selector():
    total=0
    for f in range(256):
        s=Image(f,HOME,HOME)
        for p,g in product(range(2),range(128)):
            want=(f==2*g and p==g%2)
            need(s.authorized(p,g)==want,"gate")
            result,start=ask(s,p,g)
            need(start==want and (result!=s)==want,"pulse route")
            total+=1
        if f==255:
            need(s.freeze(127)==s==s.install(127)==s.stage(127,0),"fault")
    print("PASS",total,"selector, port and request-generation combinations.")


def transfers():
    n=0
    for generation in range(127):
        old=Image(2*generation,HOME,BLANK) if generation%2==0 else Image(2*generation,BLANK,HOME)
        need(old.freeze(generation,idle=False)==old and old.freeze(generation,durable=False)==old,
             "in-flight freeze or precommit loss")
        frozen=old.freeze(generation)
        for order in permutations(range(4)):
            s=frozen
            for i in order:
                need(s.install(generation)==s,"partial copy")
                need(s.stage(generation,i,durable=False)==s,"interrupted stage")
                need(s.stage(generation,i,readable=False)==s,"missing source")
                s=s.stage(generation,i)
                need(not any(ask(s,p,generation)[1] for p in (0,1)),"not quiescent")
            need(s.install(generation,directory_ok=False)==s.install(generation,durable=False)==s,
                 "unverified or unpublished")
            live=s.install(generation)
            need(live.fence==2*(generation+1) and live.bank(live.source)==HOME,"target")
            need(live.install(generation)==live.freeze(generation)==live,"replayed transfer")
            n+=1
    need(Image(254).freeze(127).fence==254 and n==3048,"counter wrap")
    print("PASS",n,"ordered four-seat copies across all generations, no counter reuse.")


def monitor():
    # Keep all four seat words, including the standby's potentially stale
    # image, and count starts for just one fixed grant. No permission renewal.
    start=Image()
    pending=deque([(start,0)])
    reached=set(pending)
    count=0
    while pending:
        s,n=pending.popleft()
        need(len(reached)<10000,"bound")
        g=s.generation
        choices=[]
        if s.frozen:
            for i in range(4):
                choices.append((s.stage(g,i),n))
                choices.append((s.stage(g,i,clear=True),n))
            for clear in [False,True]:
                choices.append((s.install(g,clear=clear),n))
        else:
            if g<2:choices.append((s.freeze(g),n))
        for p,r,where in product(range(2),range(3),("old","committed","complete")):
            changed,lit=ask(s,p,r,where)
            choices.append((changed,n+int(lit)))
        for future,hits in choices:
            need(hits<=1,"double spend")
            if hits:
                need(future.bank(future.source)[1] in (0,0x1422),"published stale grant")
            count+=1
            if (future,hits) not in reached:
                reached.add((future,hits))
                pending.append((future,hits))
    need(any(s.fence==4 and n==1 for s,n in reached),"vacuous")
    print("PASS fixed-grant closure over A to B to A:",len(reached),"states,",count,"successors.")


def household():
    s=Image()
    # Deliberate negative control: recopying a pre-spend backup resurrects a grant.
    backup=s.a
    after,first=ask(s,0,0)
    bad=Image(2,after.a,backup)
    need(first and ask(bad,1,1)[1],"naive backup counterexample")
    quiet,n=ask(s,0,0,"committed")
    need(quiet==after and n==0,"missing physical witness")
    stale=after.freeze(0)._replace(b=backup)
    need(stale.install(0)==stale,"stale recovery accepted")
    emergency=relocate(after,clear=True)
    need(emergency.b==BLANK and not ask(emergency,1,1)[1],"cold reset")
    total=0
    for i,lamp in product(range(4),range(2)):
        original=unpack(HOME[i])
        tag=active(i,original,lamp)
        for cut in ("old","committed","complete"):
            s,h=Image().transact(0,0,i,ASK,lamp,offer=tag,cut=cut)
            moved=relocate(s)
            need(moved.a==moved.b and moved.fence==2,"copy")
            need(not moved.transact(0,0,i,ASK,lamp,offer=tag)[1],"old reader")
            need(not moved.transact(1,0,i,ASK,lamp,offer=tag)[1],"old letter")
            finished,k=moved.transact(1,1,i,ASK,lamp,offer=tag)
            need(h+k==int(tag is not None and cut!="committed"),"spend history")
            need(not finished.transact(1,1,i,ASK,lamp,offer=tag)[1],"retry")
            total+=1
    # Renewal changes only the new owner. A cannot grant itself a later renewal.
    moved=relocate(Image())
    need(moved.transact(0,0,1,RENEW)[0]==moved,"stale grant mutation")
    new=moved.transact(1,1,1,RENEW)[0]
    need(not ask(new,1,1)[1] and relocate(new).a==new.b,"renewal")
    print("PASS",total,"seat, lamp and spend schedules, administrative fencing and cold recovery.")
    print("Negative control: blind backup restore produced two starts. Safe handoff preserved one.")


if __name__=="__main__":
    signatures()
    selector()
    transfers()
    monitor()
    household()
