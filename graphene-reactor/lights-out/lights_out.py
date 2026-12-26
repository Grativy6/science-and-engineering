"""Lights Out. A synthetic stop-and-wait receipt link, no hardware I/O.

python -B lights_out.py check
python -B lights_out.py demo
"""
from collections import Counter, deque
from itertools import product
from typing import NamedTuple
import json
import sys

SOURCE = 9
BOOT, IDLE, SEND, ACK = -1, -2, -3, -4
NAMES = {BOOT:"boot",IDLE:"ready",SEND:"offer",ACK:"reply"}
ENDPOINTS = ("sender","receiver","both")


def need(ok,msg):
    if not ok:
        raise ArithmeticError(msg)


def view(image):
    """Low bits (X,Y) yield (turn = X xor Y, verdict = X)."""
    x,y = (image>>1)&1,image&1
    return ((x^y)<<1 | x) if image&4 else None


def encode(record):
    x,turn = record&1,record>>1
    return 4 | (x<<1) | (x^turn)


def tag(record):
    return "blank" if record is None else f"{SOURCE}/{record>>1}/{'M' if record&1 else 'E'}"


def next_record(image,verdict):
    last=view(image)
    return ((2 if last is None else (last&2)^2) | verdict)


def write_address(image,target):
    """Choose a changed data bit before ever publishing the valid bit."""
    if target<0:
        return 0
    diff = image^encode(target)
    for bit in (2,1,4):
        if diff&bit:
            return bit
    return 0


def program(image,target,raw=None):
    mask=write_address(image,target)
    need(mask!=0, "no redundant write")
    # One address is one byte. Only 00 decodes as logical one.
    value = bool(encode(target)&mask) if raw is None else raw==0
    return (image & ~mask) | (mask if value else 0)


class Link(NamedTuple):
    tx: int = 0
    rx: int = 0
    left: int = BOOT
    right: int = BOOT


class Observer(NamedTuple):
    """Independent test oracle. Never fed into the link."""
    sent: object = None
    received: object = None
    due: bool = False


def observe(q,t,obs):
    a,b=obs.sent,obs.received
    pending=obs.due
    if view(q.tx)!=view(t.tx):
        need(not pending and q.left>=0 and view(t.tx)==q.left, ("bad commit",q,t,obs))
        need((q.left>>1)==(1 if a is None else (a>>1)^1), "turn")
        a,pending=q.left,True
    if view(q.rx)!=view(t.rx):
        need(pending and q.right==a and view(t.rx)==a, ("duplicate or invented delivery",q,t,obs))
        b,pending=a,False
    need(view(t.tx)==a and view(t.rx)==b, "loss of durable record")
    need(pending == (a!=b), "wrong pending status")
    if t.left==IDLE:
        need(not pending and t.right<0, "ready before durable acceptance")
    if t.right==ACK:
        need(not pending and b is not None and a==b,"false ack")
    return Observer(a,b,pending)


def cut(q,side,raw=None):
    # If only the opposite controller resets, an active write can still
    # complete on its own controller. A lost receiver ACK is volatile.
    need(side in ENDPOINTS,"bad endpoint")
    s=side!="receiver"
    r=side!="sender"
    a=write_address(q.tx,q.left) if s else 0
    b=write_address(q.rx,q.right) if r else 0
    need(not (a and b),"concurrent programming excluded")
    need((raw is not None)==bool(a or b),"supply byte only at active loss")
    if raw is not None:need(0<=raw<=255,"bad byte")
    return Link(program(q.tx,q.left,raw) if a else q.tx,
                program(q.rx,q.right,raw) if b else q.rx,
                BOOT if s else q.left,BOOT if r else q.right)


def receive(q,source,payload):
    if source!=SOURCE or q.right!=IDLE or payload not in range(4):
        return q
    prior=view(q.rx)
    if prior==payload:
        return q._replace(right=ACK)
    if prior is None and payload<2:
        return q
    if prior is not None and (prior>>1)==(payload>>1):
        return q # same turn but conflicting verdict
    return q._replace(right=payload)


def act(q,event):
    if event in ("M","E"):
        if q.left!=IDLE:return q
        return q._replace(left=next_record(q.tx,int(event=="M")))
    if event=="drop":
        return q._replace(right=IDLE) if q.right==ACK else q
    if event=="wrong-source":
        return receive(q,SOURCE+1,3)
    need(event=="tick","unknown input")
    if q.left==BOOT:
        return q._replace(left=IDLE if view(q.tx) is None else SEND)
    if q.right==BOOT:
        return q._replace(right=IDLE)
    if q.left>=0:
        if write_address(q.tx,q.left):
            return q._replace(tx=program(q.tx,q.left))
        return q._replace(left=SEND) # readback and completion barrier
    if q.right>=0:
        if write_address(q.rx,q.right):
            return q._replace(rx=program(q.rx,q.right))
        return q._replace(right=ACK)
    if q.right==ACK:
        if q.left==SEND and view(q.tx)==view(q.rx):
            return q._replace(right=IDLE,left=IDLE)
        return q._replace(right=IDLE)
    if q.left==SEND:
        return receive(q,SOURCE,view(q.tx))
    return q


def program_loss(q,side):
    return ((side!="receiver" and write_address(q.tx,q.left)) or
            (side!="sender" and write_address(q.rx,q.right)))


def drain(q,obs):
    initial_due=obs.due
    original=obs.sent
    for n in range(25):
        if q.left==q.right==IDLE:
            need(not obs.due and (not initial_due or obs.received==original),"undelivered")
            return n
        t=act(q,"tick")
        obs=observe(q,t,obs)
        q=t
    raise ArithmeticError("failed to drain")


def check():
    records=range(4)
    for a,b in product(records,repeat=2):
        if (a>>1)==(b>>1):continue
        old,new=encode(a),encode(b)
        need((old^new) in (1,2) and view(old)==a and view(new)==b,"Gray neighbor")
        for raw in range(256):
            need(view(program(old,b,raw)) in (a,b),"false torn endpoint")
    todo=deque([(Link(),Observer())])
    seen=set()
    stats=Counter()
    worst=0
    while todo:
        q,obs=item=todo.popleft()
        if item in seen:continue
        need(len(seen)<25000,"state budget exceeded")
        seen.add(item)
        worst=max(worst,drain(q,obs))
        def add(t):
            snapshot=observe(q,t,obs)
            stats["transitions"]+=1
            if (t,snapshot) not in seen:
                todo.append((t,snapshot))
        for event in ("tick","M","E","drop","wrong-source"):
            t=act(q,event)
            if event=="wrong-source" or (event in ("M","E") and q.left!=IDLE):
                need(t==q, "unexpected input accepted")
            if event=="tick" and q.left==SEND and q.right==IDLE and obs.due:
                need(t.right==obs.sent,"wrong receiver target")
            add(t)
        for side in ENDPOINTS:
            mask=program_loss(q,side)
            if not mask:
                add(cut(q,side))
                stats["between"]+=1
                continue
            stats["cut_sites"]+=1
            owner="sender" if write_address(q.tx,q.left) else "receiver"
            # Every raw outcome is checked. Enqueue once per distinct child.
            outcomes=set()
            for raw in range(256):
                t=cut(q,side,raw)
                results=observe(q,t,obs)
                outcomes.add((t,results))
                stats["torn"]+=1
                stats[owner+"_"+str(mask)]+=1
                stats["transitions"]+=1
            need(len(outcomes)==2,"byte classes")
            for child in sorted(outcomes,key=str):
                if child not in seen:todo.append(child)
    need(stats["transitions"]==len(seen)*8+255*stats["cut_sites"],"coverage")
    need(stats["torn"]==256*stats["cut_sites"],"raw count")
    need(all(stats[name+"_"+str(k)] for name in ("sender","receiver") for k in (1,2,4)),"cells")
    need(all(any(view(q.tx)==i and view(q.rx)==i and q.left==q.right==IDLE for q,o in seen)
             for i in records),"unreachable stable verdict")
    need(all(any(view(q.tx)==i and q.right==ACK for q,o in seen) for i in records),"ack coverage")
    need(all(any(view(q.tx)==i and q.left==SEND and not o.due for q,o in seen)
             for i in records),"retry coverage")
    # Negative controls outside the contract.
    # Ordinary turn/label packing, 01 -> 10, can tear to 00 or 11.
    need(((1&2)|(2&1))==0 and ((1&1)|(2&2))==3,"ordinary packing")
    # Two commits after boot. The first M/1 frame can be replayed as if new.
    old=Link(encode(0),encode(0),IDLE,IDLE)
    need(receive(old,SOURCE,3).right==3,"undelayed-link boundary")
    need(receive(old,SOURCE,1)==old,"same-turn conflict")
    return {"states":len(seen),"max_drain_ticks":worst,"counts":dict(stats),
            "nonblank_transitions":8, "negative_controls":["two independent natural bits","stale M/1 after E/0"],
            "status":"passed"}


def trace(words):
    q=Link()
    obs=Observer()
    for word in words.split():
        action,sep,v=word.partition(":")
        raw=int(v,16) if sep else None
        t=cut(q,action,raw) if action in ENDPOINTS else act(q,action)
        obs=observe(q,t,obs)
        event=("commit" if view(t.tx)!=view(q.tx) else "accept" if view(t.rx)!=view(q.rx)
               else "acknowledged" if q.right==ACK and t.left==IDLE and q.left==SEND
               else "duplicate" if q.right==IDLE and t.right==ACK else "-")
        q=t
        yield {"input":word,"sender":tag(view(t.tx)), "receiver":tag(view(t.rx)),
               "left":NAMES.get(q.left,"writing"),"right":NAMES.get(q.right,"writing"),
               "sourceBits":format(t.tx,"03b"),"sinkBits":format(t.rx,"03b"),
               "observation":event,"owed":obs.due}


DEMO="tick tick M tick tick tick tick tick tick tick both tick tick tick tick M tick tick tick both:00 tick tick tick tick"

if __name__=="__main__":
    if sys.argv[1:]==["check"]:
        print(json.dumps(check(),indent=2,sort_keys=True))
    else:
        words=DEMO if sys.argv[1:] in ([],["demo"]) else " ".join(sys.argv[1:])
        for row in trace(words):
            print(row["input"].ljust(11),row["sourceBits"],row["sender"].ljust(6),
                  row["sinkBits"],row["receiver"].ljust(6),row["observation"])
