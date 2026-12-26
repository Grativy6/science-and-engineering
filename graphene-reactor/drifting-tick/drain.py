"""Couple a hypothetical oscillator slope to the One More Tick schedule.

Units: ms, mA, ohms, uF. Frequency multiplier = 1 + beta * (V0 - rail).
Only the sample clock drifts. Wall-time budgets are independent upper envelopes.
"""
from fractions import Fraction as F
from pathlib import Path
import sys
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent/"one-more-tick")]
from hold_up import Spec, phases, FAST, SLOW, require
from drift import original_m, adjusted_m, late_e, sample, rows21, revised, decode


def stages(s, period, gap):
    first = period*s.interval
    for key,start,end,i in phases(s,period)[1:]:
        if key=="wait2":
            end = first+gap
        elif key.endswith("2"):
            start += gap-first
            end += gap-first
        require(end>start, "no room to rearm")
        yield key,end-start,i


def power(s, period, gap):
    # Integral to tick two and lowest voltage through verification.
    q=area=F(0)
    vmin=s.initial
    fail=None
    for key,dt,i in stages(s,period,gap):
        drop=q/(s.cap*s.retained)+i*s.resistance/1000
        q+=dt*i
        rise=dt*i/(s.cap*s.retained)
        if key.endswith("1") or key=="wait2":
            area+=dt*(drop+rise/2)
        vmin=min(vmin,s.initial-drop-rise)
        if vmin<=s.floor and not fail:
            fail=key
    return area,vmin,fail


def run(cap,slope,period=SLOW):
    # Bound the phase root and certify its power status at both endpoints.
    s=Spec(cap=F(cap))
    b=F(slope)/10**6
    g=period*s.interval
    require(100<=cap<=220 and abs(b)<=F(".002"),"demo limits")
    lo,hi=g-F(".1"),g+F(".1")
    def residual(x):
        return x+b*power(s,period,x)[0]-g
    require(residual(lo)<0<residual(hi),"root bracket")
    for _ in range(54):
        mid=(lo+hi)/2
        if residual(mid)<0: lo=mid
        else: hi=mid
    _,v,failure=power(s,period,hi)
    require(power(s,period,lo)[2]==failure, "resolve floor crossing")
    return (lo-g)*10**9,(hi-g)*10**9,v,failure


def check():
    n=0
    for cap in (100,150,220):
        for P in (FAST,SLOW):
            prev=None
            for slope in (-2000,-20,-1,0,1,20,2000):
                a,z,v,fail=run(cap,slope,P)
                require(z-a<F("1e-6") and (prev is None or z<prev),"ordering")
                require(fail==("data2" if cap==100 else None),"supply")
                if not slope: require(a<=0<=z,"no drift")
                if cap==150 and P==SLOW and abs(slope)<=1:
                    print(slope, "ppm/V ->",float(z),"ps,",float(v),"V min")
                prev=a
                n+=1
    # Run the actual two pulse histories at their own periods. Validate both
    # ends of each root enclosure against the independent response recurrence.
    for hist,slope,want in [(original_m,1,["E","M"]),(adjusted_m,1,["E","E"]),
                            (late_e,-1,["M","M"])]:
        a,z,v,fail=run(150,slope,F(hist[1]))
        pair=sample(*hist,a)
        require(not fail and sample(*hist,z)==pair,"power and aperture")
        answers=[decode(fn(),*pair)[-1] for fn in [rows21,revised]]
        require(answers==want and answers[0]!=hist[0],"wrong answer check")
        print(hist[0],slope,"ppm/V",float(z),"ps",pair,answers)
    print("PASS",n,"rail/slope cases and three powered but wrong cases.")


if __name__=="__main__":
    check()
