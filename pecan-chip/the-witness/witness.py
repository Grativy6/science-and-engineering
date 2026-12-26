"""The Witness: one fixed lamp, one physical grant slot, two independent rails.
Run python -B witness.py with Python 3.10+. No hardware access.
"""
from typing import NamedTuple
from collections import deque, Counter
from fractions import Fraction as F

FF=255
EVENTS=("idle","grant","ask","stop","main","blackout","replace","miss","inhibit")
# Panel is independent, maintained and one-shot. 0 unissued, 1 granted, 2 withdrawn.
# A request is a current trusted-port level at admission, not a claim about who sent it.
class State(NamedTuple):
    panel:int=0
    gate:str="idle"
    seal:int=FF
    observer:str="idle"
    proof:int=FF


def check(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


def edge(s, event):
    # A single qualified rising transition. Main loss and stop dominate.
    return s.gate=="ready" and s.panel==1 and event in ("idle","grant","ask","miss")


def trace(s):
    if s.proof==0 and s.seal==0:
        return "seen"
    if s.seal!=FF:
        return "retired / unknown"
    return "no start"


def transition(s, event, raw=None):
    """One ordered event. 'main' is isolated loss. 'blackout' loses both rails.
    'inhibit' models an unqualified reference or undercharged reserve.
    'miss' models an edge too brief for the observer. No false positives.
    """
    if event not in EVENTS:
        raise ValueError(event)
    panel,gate,seal,obs,proof=s
    torn=(gate=="seal" and event in ("main","blackout")) or (obs=="write" and event=="blackout")
    if torn!=(raw is not None) or (torn and not 0<=raw<=FF):
        raise ValueError("provide one surviving byte exactly during interrupted programming")
    if event=="replace":
        return s  # host-only stutter, no gate or witness edge
    if event=="stop": panel=2
    if event=="grant" and panel==0: panel=1
    if event=="blackout":
        return State(panel,"idle",raw if gate=="seal" else seal,
                     "idle",raw if obs=="write" else proof)
    if event=="main":
        if gate=="seal": seal=raw
        gate="idle"
    elif gate=="seal":
        seal=0   # successful barrier including readback
        gate="ready" if panel==1 and event!="inhibit" else "idle"
    elif gate=="ready":
        gate="idle"
    elif event=="ask" and panel==1 and seal==FF:
        gate="seal"
    # This path gets reserve power even on isolated main failure.
    # It never controls the gate or rearms a grant.
    if edge(s,event) and event!="miss": obs="sample"
    elif obs=="sample": obs="logic"
    elif obs=="logic": obs="write"
    elif obs=="write": proof=0; obs="verify"
    elif obs=="verify": obs="idle"
    return State(panel,gate,seal,obs,proof)


def outcomes(s, event):
    if (event in ("main","blackout") and s.gate=="seal") or (event=="blackout" and s.observer=="write"):
        return range(256)
    return [None]


def normalized(s):
    return s._replace(seal=s.seal if s.seal in (0,FF) else 1,
                      proof=s.proof if s.proof in (0,FF) else 1)


def explore():
    # The external counter never enters the device. All addresses, phases,
    # panel values and counts are retained in the visited-state key.
    queue=deque([(State(),0)])
    seen=set(queue)
    counts=Counter()
    while queue:
        s,n=queue.popleft()
        check(len(seen)<1000,"unexpected state growth")
        check(not(s.gate=="seal" and s.observer=="write"),"writers conflict")
        check((s.seal==FF and s.gate=="idle" and n==0) or s.seal!=FF or s.gate=="seal","reuse")
        for event in EVENTS:
            for raw in outcomes(s,event):
                t=transition(s,event,raw)
                rising=edge(s,event)
                m=n+int(rising)
                check(not rising or (s.panel==1 and s.seal==0 and s.gate=="ready"
                      and event not in ("stop","main","blackout","inhibit")), "unlicensed")
                check(m<=1 and not(s.panel==2 and t.panel!=2),"duplicate or revival")
                check(t.seal==s.seal or s.gate=="seal","seal origin")
                check(t.proof==s.proof or s.observer=="write","proof origin")
                check(trace(t)!="seen" or m==1,"false positive")
                check(trace(t)!="no start" or m==0,"false negative")
                check(not m or t.seal==0,"unsealed effect")
                if s.observer=="write" and event=="blackout":
                    counts["torn proof"]+=1
                if s.gate=="seal" and event in ("main","blackout"):
                    counts["torn seal"]+=1
                counts["transitions"]+=1
                row=(normalized(t),m)
                if row not in seen: seen.add(row); queue.append(row)
                yield s,n,event,raw,t,m
    print("Reachable monitor states",len(seen),dict(counts))


def path(events):
    s,n=State(),0
    for word in events.split():
        e,mark,byte=word.partition("/")
        n+=int(edge(s,e))
        s=transition(s,e,int(byte,16) if mark else None)
    return s,n


def tests():
    rows=list(explore())
    # No observer state can affect the grant path.
    other={}
    for s,_,event,raw,t,_ in rows:
        k=(s.panel,s.gate,s.seal,event,raw if s.gate=="seal" else None)
        v=t[:3],edge(s,event)
        check(other.setdefault(k,v)==v,"observer gained authority")
    start="grant ask idle "
    a=path(start+"main")
    b=path(start+"idle blackout")
    c=path(start+"idle main idle idle idle")
    d=path(start+"miss main idle idle idle")
    check(a[0]==b[0]==d[0] and (a[1],b[1],d[1])==(0,1,1),"same trace")
    check(c[1]==1 and trace(c[0])=="seen","honest progress")
    check(path(start+"stop ask grant idle idle")[1]==0,"withdrawal")
    check(path("ask grant inhibit idle")[1]==0,"no advance request")
    for raw in range(256):
        for tail in ("main","blackout"):
            s,n=path("grant ask "+tail+"/"+format(raw,"02x")+" ask idle idle")
            check(n==int(raw==FF),"retry only if unspent")
        s,n=path(start+"idle main idle blackout/"+format(raw,"02x")+" ask idle idle")
        check(n==1 and (trace(s)=="seen")==(raw==0),"witness retry")
    print("PASS noninterference groups",len(other),"and 768 individual torn-write retries")
    return rows


# Hypothetical total currents with the clock, supervisor and read path included.
STAGES=(("qualify",".25","6"),("logic",".025","3"),("write",".8","10"),("verify",".05","3"))
def stack(n,area=F(".25")):
    # A parallel array of n two-cell series pairs. Each cell has area in cm^2.
    check(n>=1 and area>0,"positive stack")
    return F(80)*area*n/2, F(".20")+2*F(".28")/(area*n)


def energy(cap,ohms,extra=F(".01"),write=F(".8"),fraction=F(".8")):
    """One isolated main loss at the physical edge. mA, ms, uF, V."""
    check(cap>0 and ohms>=0 and extra>=0 and write>0 and 0<fraction<=1,"positive budget")
    q=F(0)
    volts=[]
    for name,dt,i in STAGES:
        current=F(i)+extra
        q+=current*(write if name=="write" else F(dt))
        volts.append((name,F("3.3")-q/(fraction*cap)-current*ohms/1000))
    return volts


def stored(volts,raw):
    # Map first failed stage to a digital recovery trace. All prior stages ran.
    name=next((k for k,v in volts if v<=F("2.7")),None)
    suffix={"qualify":"blackout","logic":"main blackout",
            "write":"main idle blackout/"+format(raw,"02x"),
            "verify":"main idle idle blackout",None:"main idle idle idle"}[name]
    s,n=path("grant ask idle idle "+suffix+" ask idle idle")
    check(n==1, "no duplicate")
    check((trace(s)=="seen")==((name is None or name=="verify") or
                                (name=="write" and raw==0)), "power to trace")
    return name


def sweep():
    counts=Counter()
    for area in (F(".125"),F(".25"),F(".5")):
        for n in range(1,13):
            for extra in (F(".01"),F(1),F(5)):
                for write in (F(".4"),F(".8"),F("1.6")):
                    for fraction in (F(".55"), F(".8")):
                        vs=energy(*stack(n,area),extra,write,fraction)
                        for raw in (0,42,255):
                            counts[stored(vs,raw)]+=1
    print("Stack sweep",sum(counts.values()),dict(counts))
    for cap,r in [(F(10),F(".30")),(F(22),F(".30")),stack(2),stack(3)]:
        vs=energy(cap,r)
        print(float(cap),"uF",float(r),"ohm",float(min(v for _,v in vs)),"V minimum if completed",stored(vs,255))
    check(min(v for _,v in energy(*stack(2)))<F("2.7")<
          min(v for _,v in energy(*stack(3))),"example transition")


if __name__=="__main__":
    tests()
    sweep()
