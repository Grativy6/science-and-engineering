"""Check 23 fractional bits, plus every smaller-precision counterexample.

Run python -B check_lamp_codes.py with the sibling one-clock directory. --codes I J
runs the integer classifier on an assumed valid 23-bit sensor record.
"""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
# Reuse the arithmetic in the neighboring One Clock lab.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "one-clock"))
from check_one_clock import a, a3, L, c, p, q, j, f, h, clock, response, require

N = 1 << 23
eps = F(".053")
lo, hi = F(".1438844"), F(".1438886")
lower, upper = clock(lo), clock(hi)
# label, coefficient of J, coefficient subtracted on I, inclusive cut
TESTS = (("A",1,0,6398899),("B",2,1,8903084),("C",81,70,278475584))


def decode(i,k):
    if type(i) is not int or type(k) is not int or not (0<=i<N and 0<=k<N):
        raise ValueError("expected two integers in [0, 2^23)")
    return "M" if any(d*k >= n*i+cut for _,d,n,cut in TESTS) else "E"


def witnesses(b):
    # Fixed clock and delay per history. Saturate the two allowed errors
    # in opposite directions before rounding, even at coarse precision.
    if not 0 <= b < 23:
        raise ValueError("witnesses cover b=0..22")
    dm = F(".07883626462") if b <= 21 else F(".07883623")
    e_period = lo if b <= 21 else F(".14388443")
    require(lo <= e_period <= hi and 0 <= dm <= F(".08"), "witness range")
    out = []
    for tick, shift in ((1,eps),(2,-eps)):
        middle = (1 << b)*(response(tick*lo,dm,2*c)+shift)
        ends = (1 << b)*(response(tick*e_period,F(".08"),3*c)-shift)
        k = (middle.lo+F(1,2))//1
        # Strict interior, so no dependence on a rounding convention at ties.
        for z in (middle, ends):
            require(k-F(1,2)<z<k+F(1,2), (b,tick,"shared code failed"))
        out.append(k)
    return out


def prove():
    e = eps + F(1,2*N)
    require(lo == F(".1438865")-F(".0000021") and
            hi == F(".1438865")+F(".0000021"),"clock")
    require(1<L<lower<upper<a3 and a*L<lower*lower and
            a3<lower*lower<upper*upper<a3*a,"piece ordering")
    require(j>p>0 and q>0, "piece monotonicity")
    # Every observation is between zero and one, including rounding.
    require(2*c*(1-L/lower)-e>0, "all readings positive")
    require(3*c-p/upper+e<1 and 2*c+e<1 and
            3*c-p/a3+e<1 and 3*c-f/(upper*upper)+e<1, "no clipping")
    for label,d,n,cut in TESTS:
        slope = F(n,d)
        if label == "A":
            require(n==0, "horizontal")
            m_low = 2*c+(j-p)/(upper*upper)
        elif label == "B":
            require(slope*lower>1, "B increases with u")
            m_low = 3*c*(1-slope)+p*(slope*lower-1)/a3
        else:
            require(slope*upper<2*h and slope*lower<h,"C derivatives")
            m_low = 3*c-2*c*slope+2*c*L*(slope/lower-h/(lower*lower))
        m_low = N*d*(m_low-(1+slope)*e)
        require(m_low>cut,label+" rejects some M")
        # E2 - slope*E1 is convex in the delay coordinate. At its two
        # endpoints the derivative in clock coordinate has constant sign.
        require(2*f>slope*q*upper,"E zero delay slope")
        require(2*q>3*c*slope*upper or 2*q<3*c*slope*lower,"E last delay slope")
        ceilings = []
        for z in (lower,upper):
            for e1,e2 in ((2*c-q/z,3*c-f/(z*z)),
                          (3*c-3*c*L/z,2*c-q*L/(z*z))):
                top = N*d*(e2-slope*e1+(1+slope)*e)
                require(top<cut,label+" accepts some E")
                ceilings.append(top.hi)
        require(d*(N-1)<2**31 and n*(N-1)+cut<2**31, "overflow")
        print(label,"E upper floor",max(ceilings)//1,"cut",cut,
              "M branch lower floor",m_low.lo//1)
    for bits in range(23):
        pair = witnesses(bits)
        print("b",bits,"shared codes",*pair)
    require(witnesses(22)==[1153926,2716205],"last collision")
    print("PASS. Three integer comparisons at b=23. Shared codes separately checked at every b=0..22.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes",type=int,nargs=2,metavar=("I","J"))
    args = parser.parse_args()
    if args.codes:
        try:
            print(decode(*args.codes))
        except ValueError as error:
            parser.error(str(error))
    else:
        prove()
