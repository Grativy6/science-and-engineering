"""Independent sampled event and persistence model of the local agreement."""
from typing import NamedTuple
from itertools import product
from collections import deque,Counter
from pathlib import Path
import sys,tempfile,json,subprocess as sp,hashlib
HOME=Path(__file__).resolve().parent
PARK,READY,PREP,FIRST,RUN=range(5)
NONE,RESERVE,SIGN,DROP,RETURN=range(5)
F=255
class State(NamedTuple):
    stage:int=PARK
    ticket:int=0
    sealed:int=0
    w:int=0
    a:int=0
class Pins(NamedTuple):
    writer:int=1
    reader:int=1
    grant:int=0
    stop:int=0
    quiet:int=1
    end:int=0
    pulse:int=0
class Out(NamedTuple):
    ready:int
    running:int
    issue:int
    veto:int
    pending:int
    ack:int
    cmd:int

def require(v,desc):
    if not v:raise ValueError(desc)

def edge(s,p=Pins()):
    """See pins and earlier stopped history, then sample one rising edge."""
    h,t,k,w,a=s
    if not(p.writer and p.reader):
        return Out(0,0,0,1,0,0,NONE),State(w=w,a=a)
    if p.stop or p.pulse:t=0
    blank=(w,a)==(0,0)
    reading=h in (FIRST,RUN)
    live=reading and t and (w,a)==(F,0)
    ack=h==PARK and a==F and w!=0
    offer=h==READY and blank and t
    cmd=NONE
    sampled=0
    new=h
    credit=t
    if h==PARK:
        credit=0
        if w:
            if a==F:cmd=DROP
            elif p.quiet:
                sampled=1
                if k:cmd=SIGN
        elif a:cmd=RETURN
        elif p.quiet and not (p.grant or p.stop):
            new=READY;credit=1
    elif h==READY:
        if not offer:new=PARK
        elif p.grant:new=PREP
    elif h==PREP:
        if a:new=PARK
        elif w!=F:cmd=RESERVE
        else:new=FIRST if t else PARK
    elif h==FIRST:new=RUN if live else PARK
    elif h==RUN:
        if not live or p.end:new=PARK
        if p.end:credit=0
    pending=w!=0 and not live and (h!=PREP or not t)
    return Out(*map(int,(offer,reading,h==FIRST and live,not live,pending,ack,cmd))),State(new,credit,sampled,w,a)

def write(s,cmd,mask=F):
    if cmd==RESERVE:return s._replace(w=s.w|mask)
    if cmd==SIGN:return s._replace(a=s.a|mask)
    if cmd==DROP:return s._replace(w=s.w&~mask)
    if cmd==RETURN:return s._replace(a=s.a&~mask)
    return s

def restart(s):return State(w=s.w,a=s.a)
def bucket(v):return v if v in (0,F) else 1
def norm(s):return s._replace(w=bucket(s.w),a=bucket(s.a))
def binval(values):
    b=0
    for v in values:b=(b<<1)|int(v)
    return b
def reg(s):return (s.stage<<2)|(s.ticket<<1)|s.sealed
def rtl(tmp):
    count=0
    with (tmp/"vectors.txt").open("w") as stream:
        for h,t,k,w,a in product(range(5),range(2),range(2),(0,1,F),(0,1,F)):
            s=State(h,t,k,w,a)
            for bits in product(range(2),repeat=7):
                o,n=edge(s,Pins(*bits))
                stream.write(" ".join(f"{v:x}" for v in (reg(s),w,a,binval(bits),binval(o[:-1])*8+o.cmd,reg(n)))+"\n")
                count+=1
    sp.run(["iverilog","-g2012","-s","test","-o","compare",HOME/"mailbox.sv",HOME/"check.sv"],cwd=tmp,check=True)
    result=sp.check_output(["vvp","compare"],cwd=tmp,text=True)
    require(result.splitlines()[:2]==[f"one_step {count}","cold_pairs 65536"],result)
    return dict(comparisons=count,cold=65536)

def cut_options(s,c):
    # Interrupted programming can only change addressed bits towards the target.
    # All non-endpoint bytes are equivalent to the controller. From a partial
    # value the next interrupted write can stay partial or reach its target.
    yield restart(s)
    if c:
        for mask in (1,2,F):yield norm(restart(write(s,c,mask)))

def explore():
    # Ghost fields record fresh approval, whether a live turn still owes an
    # ACK, and the earlier observation of a quiet, closed reader.
    start=(State(),False,False,False)
    todo=deque([start]);known={start};visits=0;steps=0
    def push(v):
        nonlocal steps
        steps+=1
        if v not in known:todo.append(v);known.add(v)
    while todo:
        s,fresh,owed,seen=todo.popleft()
        require(not owed or s.w!=0,"source cleared while unpaid")
        for bits in product(range(2),repeat=7):
            visits+=1
            p=Pins(*bits);o,n=edge(s,p)
            power=p.reader and p.writer
            abort=not power or p.stop or p.pulse
            if not o.veto:
                require(fresh and not abort and s.w==F and not s.a,"unbacked permission")
            if o.issue:require(fresh and not owed and not abort,"stale admission")
            if o.cmd==RESERVE:require(not s.a and not owed,"overlapping reservation")
            if o.cmd==SIGN:require(o.pending and seen and o.veto and not o.running and p.quiet,"early signature")
            if o.cmd==DROP:require(o.ack and s.a==F and not o.running,"early source clear")
            if o.cmd==RETURN:require(not s.w and not owed,"old receipt")
            if o.ack:require(s.w and s.a==F and not o.running,"invalid receipt")
            new_owed=(owed or bool(o.issue)) and not o.ack
            if new_owed and power and o.veto:require(o.pending,"no pending notice")
            armed=(not abort and ((fresh and n.stage in (PREP,FIRST,RUN)) or
                  (s.stage==READY and p.grant and o.ready)))
            observed=bool(power and s.stage==PARK and p.quiet and s.w and s.a!=F)
            for nxt in {n,write(n,o.cmd)}:
                push((norm(nxt),bool(armed),new_owed,observed))
            # A cut destroys volatile credit and any sample in flight. Only a
            # durable ACK already seen by the source permits its obligation to end.
            for v in set(cut_options(s,o.cmd)):push((v,False,new_owed,False))
    return dict(states=len(known),input_cases=visits,successors=steps)

def progress():
    # Arbitrarily many power faults may postpone progress. Measure from the
    # last recovery with both rails stable, quiet output and completing writes.
    counts=Counter()
    for w,a in product((0,1,F),repeat=2):
        s=State(w=w,a=a)
        for i in range(1,8):
            o,n=edge(s);s=write(n,o.cmd)
            if s.stage==READY:counts[i]+=1;break
        else:raise ValueError("stable recovery failed")
    return dict(bound=max(counts),classes=dict(sorted(counts.items())))

def negative():
    # If a sender drops its only copy on observation rather than durable ACK,
    # the crash state is identical to cold idle. An old high ACK also clears
    # the next notice immediately if the zero-return barrier is removed.
    cold=State()
    early=restart(State(PARK,0,1,0,0))
    require(early==cold,"volatile observation survived")
    stale=State(PARK,0,0,F,F)
    o,_=edge(stale)
    require(o.cmd==DROP and not stale.sealed,"stale receipt fixture")
    return dict(early_clear=[early.w,early.a],old_ack_would_clear=True)

def main(path):
    with tempfile.TemporaryDirectory(prefix="custody-") as td:
        row=dict(rtl=rtl(Path(td)),graph=explore(),recovery=progress(),controls=negative(),
                 rtl_sha=hashlib.sha256((HOME/"mailbox.sv").read_bytes()).hexdigest())
    with path.open("x") as f:json.dump(row,f,indent=2);f.write("\n")
    print(row)
if __name__=="__main__":main(Path(sys.argv[1]))
