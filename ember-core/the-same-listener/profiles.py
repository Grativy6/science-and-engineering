"""Compile an existing audience at a trusted, quiescent cutover."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"the-second-answer"))
from knowledge import WORDS, Policy, NAMES, HOLD, require
sys.path.pop(0)
sys.path.insert(0,str(HERE.parent/"tomorrows-peaches"))
from harvest import INITIAL, deliver, partition
sys.path.pop(0)

EMPTY=(255,0)
MOVES={8:1,9:2,10:3,11:-1,12:-2,13:-3}
TAG=9<<124


def histories():
    """Regenerate both complete families, preserving their set identifiers."""
    for i,s in enumerate(Policy().states[1:],1):
        yield 0,i,tuple(4*u for u in s)
    seen={INITIAL}
    queue=[INITIAL]
    for i,s in enumerate(queue,1):
        yield 1,i,s
        def insert(child):
            if child not in seen:
                seen.add(child)
                queue.append(child)
        if s[0]%4==0:
            for d in (1,2,3,None):insert(deliver(s,d))
        for q in range(7):
            for _,child in sorted(partition(s,q).items()):
                insert(child)


def positions(s):
    """Group historical counts by the current (stock, capacity)."""
    slots={}
    for w in s:
        x=w//28
        slots.setdefault((x+w%4,1+(w//4)%7),set()).add(x)
    return slots


def compile_profile(slots):
    ranges=[EMPTY]*7
    uniform=True
    for n,k in slots:
        lo,hi=ranges[k-1]
        if (lo,hi)!=EMPTY and (n-lo)%k:uniform=False
        ranges[k-1]=min(lo,n),max(hi,n)
    return tuple(ranges),uniform


def record(profile,n,k):
    ranges,uniform=profile
    return TAG | (k<<121) | (n<<113) | (int(uniform)<<112) | sum(
        (lo+(hi<<8))<<(16*i) for i,(lo,hi) in enumerate(ranges))


def migrate(s,real):
    # 's' must come from the trusted old transcript, never the requester.
    require(s and real in s, "missing history or wrong source")
    slots=positions(s)
    require(len({n for n,k in slots})>=2 and len({w//28 for w in s})>=2,"already disclosed")
    return record(compile_profile(slots),real//28+real%4,1+real//4%7)


def native(profile):
    """If available, the original 12-bit word needs only one lower endpoint."""
    cells=[(k,lo,hi) for k,(lo,hi) in enumerate(profile[0],1) if (lo,hi)!=EMPTY]
    return len(cells)==1 and cells[0][2]==cells[0][1]+1


def answer(profile,q):
    ranges,uniform=profile
    if q==3 and not uniform:return HOLD
    values=set()
    for k,(lo,hi) in enumerate(ranges):
        if (lo,hi)!=EMPTY:
            values.add(WORDS[7*lo+k][q])
            values.add(WORDS[7*hi+k][q])
    return next(iter(values)) if len(values)==1 else HOLD


def translate(profile,d):
    ranges,uniform=profile
    shifted=[]
    for lo,hi in ranges:
        if (lo,hi)==EMPTY:shifted.append(EMPTY)
        elif lo+d<0 or hi+d>255:return None
        else:shifted.append((lo+d,hi+d))
    return tuple(shifted),uniform
