"""Drifting Tick. Exact row certificates and direct pulse counterexamples.
Use python -B drift.py with One Clock and No Tables in the checkout.
"""
from pathlib import Path
import sys
from fractions import Fraction as F

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent/'no-tables'), str(here.parent/'one-clock')]
from check_one_clock import clock, response, require, c, p, q, j, f, L
from check_arithmetic import N, Q, BASE, LOW, rows21

P0, P1 = F(".1438844"), F(".1438886")
l, r = clock(P0), clock(P1)
SCALE = 10**11  # picoseconds in the illustrative 100 ms interval
HALF = F(1, 2)
E = F(".053")


def revised():
    # The right-hand groups and special low group are unchanged.
    yield 0, 0
    d = 0
    for _ in range(14):
        yield BASE+d, LOW+(221*d+109)//128
        if d < 7:
            d = 2*d+1
        elif d < 47:
            d = (15*d+5)//8
        else:
            d = (117*d)//32-74
    yield from list(rows21())[15:]


def certificate(rows, early_ps, late_ps, noise=E):
    """All P, delays, noise and aperture shifts inside these CLOSED bounds.
    Second aperture 2P+h. Its exponential coordinate z scales by exp(-5h).
    """
    early, late = F(early_ps)/SCALE, F(late_ps)/SCALE
    require(0 <= early <= F(".001") and 0 <= late <= F(".001"), "aperture")
    require(0 <= noise <= E, "noise")
    # First instant relative to the delayed pulse is in slice 1 or 2.
    # Second instant is in slice 3 or 4, whose middle rate extends through slice 2.
    w = F(7,80)
    require(0 < P0-F(".08") and P1 < 2*w and
            2*w < 2*P0-F(".08")-early and 2*P1+late < 4*w, "response pieces")
    up, down = clock(early), 1/clock(late)
    rows = list(rows)
    require(len(rows)==21 and rows[0]==(0,0), "partition")
    score = []
    for k,(lo,cut) in enumerate(rows):
        hi = (rows[k+1][0] if k+1<len(rows) else N)-1
        require(0<=lo<=hi<N and 0<=cut<Q and (k==0 or cut>rows[k-1][1]), "range")
        v = (lo-HALF)/N-noise
        t = min((L/l).hi, max(1-v/(2*c), ((3*c-v)/p).hi))
        # M's rising piece is worst early, its falling piece is worst late.
        lower = min((3*c-p*t*up/l).lo, (2*c+(j-p)*down/(r*r)).lo)
        md = Q*(lower-noise)-(cut-HALF)
        require(md>0, ("middle",k,float(md)))
        score.append((md,k,"M"))
        v = (hi+HALF)/N+noise
        if v < min((3*c*(1-L/l)).lo, (2*c-q*L/l).lo):
            continue
        t = max((1/r).lo, min(1-v/(3*c), ((2*c-v)/q).lo))
        z = max((t/r).lo, (t*t/L).lo)*down
        upper = max((2*c-q*z).hi,(3*c-f*z).hi)
        ed = cut-HALF-Q*(upper+noise)
        require(ed>0, ("ends",k,float(ed)))
        score.append((ed,k,"E"))
    return min(score),len(score)


def sample(shape, period, delay, shift):
    # Independent recurrence, no row envelope or closed-form optimization here.
    P, d, h = F(period), F(delay), F(shift)/SCALE
    require(P0<=P<=P1 and 0<=d<=F(".08"), "witness domain")
    sign = 1 if shape=="M" else -1
    outer = F(4,5) if shape=="M" else F(6,5)
    out = []
    for instant,e,n in [(P,sign*E,N),(2*P+h,-sign*E,Q)]:
        reading = (response(instant,d,outer)+e)*n
        require(round(reading.lo)==round(reading.hi) and 0<=reading.lo<reading.hi<n,
                "independent rounding enclosure")
        out.append(round(reading.lo))
    return tuple(out)


def decode(rows, i, j2):
    k,cut = max((k,b) for k,(a,b) in enumerate(rows) if a<=i)
    return k,cut,"M" if j2>=cut else "E"


original_m = ("M",P0,".07883566582376553176")
adjusted_m = ("M",P0,".07883599588252921063")
late_e = ("E",".14388443751952431399",".08")
twin_m = ("M",P0,".07883624342")


def check():
    for name,rows,early,late,noise in [
        ("as built",rows21,"73.267","261.982",E),
        ("revised",revised,"485.747","261.982",E),
        ("as built, tighter signal",rows21,"740000","420000",F(".05299")),
        ("revised, tighter signal",revised,"740000","420000",F(".05299"))]:
        (margin,k,shape),count = certificate(rows(),early,late,noise)
        print(name, "PASS ps [-"+early+", "+late+"]", count, "inequalities.",
              "Min clearance (codes)",float(margin),"row",k,shape)
    for hist,h,expected,who in [
        (original_m,"-73.268",(1153933,5432422),rows21),
        (adjusted_m,"-485.748",(1153929,5432415),revised),
        (late_e,"261.983",(1153926,5432410),rows21),
        (late_e,"261.983",(1153926,5432410),revised)]:
        plain = sample(*hist,0)
        shifted = sample(*hist,h)
        require(shifted==expected and plain[0]==shifted[0], "rounded codes")
        require(decode(who(),*plain)[2]==hist[0]!=decode(who(),*shifted)[2],"flip")
        print(who.__name__,hist[0],h,"ps",plain,"->",shifted,decode(who(),*shifted))
    require(decode(revised(),*sample(*original_m,"-73.268"))[2]=="M","repair")
    require(sample(*twin_m,0)==sample(*late_e,"261.983"),"same pair")
    require(sample(*twin_m,"261.983")==sample(*late_e,"261.983"),"same shift")
    # A certified 20 ppm bound on instantaneous frequency plus 50 ns timing
    # uncertainty. Integrating the frequency brackets the one-cycle interval.
    ppm=F(20,10**6)
    h=P1*ppm/(1-ppm)*SCALE+50000
    require(h<420000,"timing allocation")
    print("Both input codes collide. Clock + aperture allowance (ps)",float(h))


if __name__=="__main__":
    check()
