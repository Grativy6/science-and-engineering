"""One More Tick. Exact capacitor budget for a hypothetical detector.

Run python -B hold_up.py or python -B hold_up.py --check.
The optional replay check uses the adjacent Handoff project modules.
"""
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple
import argparse
import json

FAST, SLOW = F(".1438844"), F(".1438886")
ACQ, LOGIC, READBACK, REARM = F(".25"), F(".025"), F(".05"), F(".001")


class Spec(NamedTuple):
    interval: F = F(100)  # ms per pulse interval
    cap: F = F(150)       # nominal microfarads
    retained: F = F(".80")
    initial: F = F("3.30")
    floor: F = F("2.70")
    resistance: F = F(".30")
    extra: F = F(".01")   # leakage and other constant loads, mA
    wait: F = F(2)
    convert: F = F(6)
    logic: F = F(3)
    program: F = F(10)
    duration: F = F(".8")


class Phase(NamedTuple):
    name: str
    start: F
    end: F
    current: F


def require(test, name):
    if not test:
        raise ArithmeticError(name)


def phases(s, period=SLOW):
    if min(s.interval,s.cap,s.retained,s.floor,s.wait,s.convert,s.logic,s.program,s.duration)<=0:
        raise ValueError("positive duration, rail, capacitance and currents required")
    if s.retained>1 or min(s.resistance,s.extra)<0 or s.initial<=s.floor:
        raise ValueError("check effective fraction, R, extra load and rail limits")
    gap=period*s.interval
    job=ACQ+LOGIC+2*(s.duration+READBACK)
    if FAST*s.interval<=job+REARM:
        raise ValueError("deadline: no guaranteed time to rearm before the next tick")
    segments=[]
    def add(key,start,dt,ma):
        segments.append(Phase(key,start,start+dt,ma+s.extra))
        return start+dt
    at=F(0)
    for n in (1,2):
        at=add(f"wait{n}",at,gap*n-at,s.wait)
        at=add(f"adc{n}",at,ACQ,s.convert)
        at=add(f"logic{n}",at,LOGIC,s.logic)
        at=add(f"data{n}",at,s.duration,s.program)
        at=add(f"verify{n}",at,READBACK,s.logic)
        at=add(f"switch{n}",at,s.duration,s.program)
        at=add(f"confirm{n}",at,READBACK,s.logic)
    return segments


def budget(s=Spec(), cut=F(1), period=SLOW):
    """The cut is a multiple of the actual gap. Return rational thresholds."""
    if not 0<=cut<=2: raise ValueError("cut must be between 0 and 2 ticks")
    loss=cut*period*s.interval
    charge=F(0)
    need=F(0)
    binding=None
    points=[]
    for name,start,end,current in phases(s,period):
        start=max(start,loss)
        if end<=start:continue
        charge+=current*(end-start)
        step=current*s.resistance/1000
        head=s.initial-s.floor-step
        here=None if head<=0 else charge/(s.retained*head)
        if need is not None and (here is None or here>need):
            need,binding=here,name
        rail=s.initial-step-charge/(s.cap*s.retained)
        points.append((name,charge,rail,need,binding))
    return points


def until(s,cut,period=SLOW):
    """Independent integration: from remaining ideal plate voltage, how long
    can each load run before its own series-adjusted floor is reached?"""
    vc=s.initial
    for phase in phases(s,period):
        start=max(phase.start,cut*period*s.interval)
        if phase.end<=start: continue
        limit=s.floor+phase.current*s.resistance/1000
        available=(vc-limit)*s.retained*s.cap/phase.current
        if available<=phase.end-start:
            return phase.name,start+max(0,available)
        vc-=phase.current*(phase.end-start)/(s.cap*s.retained)
    return None,None


def describe(s,when):
    points=budget(s,when)
    stage,time=until(s,when)
    def met(name):
        limit=next(x[3] for x in points if x[0]==name)
        return limit is not None and s.cap>limit
    def uf(name):
        x=next(x[3] for x in points if x[0]==name)
        return None if x is None else float(x)
    return dict(cut_ticks=float(when), gap_ms=float(SLOW*s.interval),
                effective_uF=float(s.cap*s.retained),charge_needed_uC=float(points[-1][1]),
                capture_threshold_uF=uf("adc2"),confirmed_threshold_uF=uf("confirm2"),
                binding_stage=points[-1][-1],capture=met("adc2"),published=met("switch2"),
                confirmed=met("confirm2"),first_failure=stage,
                ms_after_loss=None if time is None else float(time-when*SLOW*s.interval),
                min_voltage_if_success=float(min(p[2] for p in points)) if stage is None else None)


def check():
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"the-handoff"))
    from handoff import Banks, begin, end, save, replay, FIRST, SECOND, lost_sample
    s=Spec()
    lost_sample()
    tests=boundaries=invalid=0
    for interval,write,prop,res,extra in product(
            (10,20,100,1000), (F(".1"),F(".8"),F(2)), (F(".55"),F(".8"),F(1)),
            (F(0),F(".3"),F(12),F(80)), (F(".01"),F("40.01"))):
        spec=s._replace(interval=F(interval),duration=write,retained=prop,resistance=res,extra=extra)
        too_fast=FAST*interval<=ACQ+LOGIC+2*(write+READBACK)+REARM
        if too_fast:
            try: phases(spec)
            except ValueError:
                invalid+=1
                continue
            raise ArithmeticError("deadline guard bypass")
        for period in (FAST,SLOW):
            g=period*spec.interval
            pts=phases(spec,period)
            require(pts[1].start==g and pts[8].start==2*g,"timing")
            require(all(x.end==y.start and x.current>0 for x,y in zip(pts,pts[1:])), "contiguity")
            cuts={F(0),F(1),F(2)}
            for p in pts:
                if p.end<=2*g:
                    cuts.update((p.end/g,(p.start+p.end)/(2*g)))
            previous=None
            for t in sorted(cuts):
                b=budget(spec,t,period)
                cap=b[-1][3]
                require(previous is None or (cap is not None and cap<=previous),"monotone loss")
                previous=cap
                if cap is None:
                    require(until(spec._replace(cap=F(10**9)),t,period)[0] is not None,"instant drop")
                else:
                    # Deliberately test exactly at the zero-margin boundary.
                    for fraction in (F(999,1000),F(1),F(1001,1000)):
                        fail,_=until(spec._replace(cap=cap*fraction),t,period)
                        require((fail is None)==(fraction>1),"boundary")
                        boundaries+=1
                fail,_=until(spec,t,period)
                require((fail is None)==(min(x[2] for x in b)>spec.floor),"integration")
                tests+=1
        for when in [0,1]:
            fast=budget(spec,when,FAST)[-1][3]
            slow=budget(spec,when,SLOW)[-1][3]
            require(fast is None and slow is None or fast is not None and slow is not None and fast<=slow,
                    "endpoint clocks")
    require(invalid==72 and tests==216*2*17,"grid size")
    for t,cap,want in [(1,47,(0,0)),(1,100,(1,0)),(1,150,(1,1)),(0,150,(0,0)),(0,220,(1,1))]:
        d=describe(s._replace(cap=F(cap)),F(t))
        require((d["capture"],d["confirmed"])==want,(t,cap,d))
    require(until(s._replace(cap=F(100)),F(1))[0]=="data2","late loss")
    # Work still owes the original J after the inactive payload tears.
    empty=Banks()
    checkpoint=save(empty,begin(empty.recover(),1,FIRST,synced=True))
    for j in (SECOND,SECOND-1):
        goal=end(checkpoint.recover(),1,j)
        for raw in range(256):
            require(save(checkpoint,goal,"data",raw).recover()==checkpoint.recover(),"torn result")
        final=save(checkpoint,goal)
        receiver,accepted=replay(final.recover(),0,True)
        require(accepted==1 and replay(final.recover(),receiver)==(receiver,0),"redelivery")
    print("PASS",tests,"phase-cut comparisons,",boundaries,"cap boundary trials,",invalid,"deadline cases")
    print("PASS 512 Handoff tears, both verdicts, retry after lost acknowledgment.")
    print("Reference cases at tick 1 and pulse start:")
    for cut in (1,0):
        print(json.dumps(describe(s,F(cut)),sort_keys=True))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    p.add_argument("--interval",type=F,default=F(100),help="ms per pulse interval")
    p.add_argument("--cap",type=F,default=F(150),help="nominal microfarads")
    p.add_argument("--cut",type=F,default=F(1),help="0=start, 1=first tick, 2=second tick")
    p.add_argument("--extra",type=F,default=F(".01"),help="constant extra load in mA")
    p.add_argument("--write",type=F,default=F(".8"),help="ms per program operation")
    p.add_argument("--esr",type=F,default=F(".3"),help="lumped series resistance in ohms")
    p.add_argument("--retained",type=F,default=F(".8"),help="effective fraction of the nominal value")
    opt=p.parse_args()
    if opt.check:
        check()
    else:
        try:
            s=Spec(interval=opt.interval,cap=opt.cap,extra=opt.extra,duration=opt.write,
                   resistance=opt.esr,retained=opt.retained)
            print(json.dumps(describe(s,opt.cut),indent=2,sort_keys=True))
        except ValueError as error:
            p.error(str(error))


if __name__=="__main__":
    main()
