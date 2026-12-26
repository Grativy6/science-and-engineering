"""Finite certificate for engineering.md. Use Python 3.9+ and ../one-clock/check_one_clock.py.

Run python -B check_corners.py. Arithmetic below uses exact fractions
and outward enclosures. The general argument lives in the accompanying note.
"""
from fractions import Fraction as F
from pathlib import Path
import sys
from math import isqrt

# Reuse the arithmetic in the neighboring One Clock lab.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "one-clock"))
from check_one_clock import (Box, box, span, require, bracket, clock, report,
                             exclude, response, a, a3, L, c, f, h, j, p, q, K,
                             A, C, uC)


def sqrt(z):
    z = box(z)
    require(z.lo > 0, "positive radicand")
    scale = 10**52
    def below(t):
        return isqrt((t.numerator*scale**2)//t.denominator)
    return Box(F(below(z.lo), scale), F(below(z.hi)+1, scale))


def B(m,n):
    return (m*f/(n*n)-q/n-c)/(1+m)


def lower(s):
    return (sqrt(h*h+4*a*L/(c-s))-h)/2


def upper_A(s):
    return sqrt(K/(c+s))


def upper_B(s):
    m = lower(s)
    t = c+s*(1+m)
    return (sqrt(q*q+4*t*m*f)-q)/(2*t)


def phi(s):
    return B(lower(s),upper_A(s))-s


def prove_box():
    # All independent period pairs and all relevant candidate gaps.
    d,g = clock(".1435"),clock(".14406")
    m = n = span(d,g)
    r = span(".10506",".10601")
    require(0 < q < p < j and K > 0 and 1 < L < a, "signs")
    require(L < m < a3 and a*L < m*m < a3*a and 1 < n*n/a3 < L, "time pieces")
    b = m*m*(f/(n*n)-r)/p
    k = m*m*(c-r+q*L/(n*n))/p
    # Cancel the positive m^2 before comparing b to the time kink.
    require(1 < m*m/a3 and (f/(n*n)-r)/p > 1/a3, "M middle at b")
    require(b < m/a < k < L and n/a < L and n/a > 1, "first delay branches")
    require(-r.lo < c-p/m+q/n < r.lo, "A first coordinate")
    require(2*f*m-q*n > 0 and 3*c*h*n-2*q*m > 0, "B and C derivative signs")

    # For any subinterval, monotonicity bounds its three-corner minimum.
    require(r.lo < A(g) and r.lo < C(d) and r.lo < B(d,g), "gap lower bound")
    pivot = clock(".14388735")
    require(A(pivot) < r.hi and C(pivot) < r.hi, "gap upper bound")
    # B on the diagonal is decreasing and never beats min(A,C).
    require(B(pivot,pivot) > r.hi, "diagonal left")
    require(3*c*d*d+j-K > 0 and c*pivot*pivot*pivot+(j-K)*pivot-K > 0,
            "diagonal right")
    print("Rectangle and three attainable corner regimes passed.")

    # Off the rectangle a matching clock already defeats the requested
    # thresholds. Fixed witnesses include all shifted rate-change times.
    exclude("0",".272",".07",".08",".105237")
    exclude(".16","1",".034","0",".103372")
    s0 = F(".1053")
    l,t = clock(".136"),clock(".16")
    require(L < l < d < g < t < a3, "outer periods")
    require(1 < uC(l) < uC(d) < L and d < a*uC(l), "C first")
    require(a*L < l*l and d*d < a3*uC(l), "C second")
    require(0 < C(l) < C(d) < s0, "low shield")
    require(a < g and a3 < g*g and t*t < a3*a, "A pieces")
    require(-s0 < c-(p-q)/g < c-(p-q)/t < s0 and 0 < A(t) < A(g) < s0,
            "high shield")
    print("Global exclusions passed for s >= 0.1053.")


def switch():
    # For s in [0.1053, 0.10601], m increases and n decreases.
    s = span(".1053",".10601")
    m = span(lower(s.lo),lower(s.hi))
    n = span(upper_A(s.hi),upper_A(s.lo))
    require(clock(".1435") < m < clock(".14406") and
            clock(".1435") < n < clock(".14406"), "inverse domain")
    dm = m*(m+h)/((c-s)*(2*m+h))
    dn_abs = n/(2*(c+s))
    b_m = (f/(n*n)+c+q/n)/((1+m)*(1+m))
    b_n_abs = (2*m*f-q*n)/(n*n*n*(1+m))
    derivative = b_m*dm + b_n_abs*dn_abs - 1
    require(derivative > F(".12"), "strictly increasing switch function")
    require(phi(s.lo)<0<phi(F(".106")), "switch exists")
    r = bracket("switch epsilon", ".0528276049986389251182602", lambda e:phi(2*e))
    return 2*r


def optimum(s, low, high, mixed):
    m,n,z = lower(s),upper_A(s),upper_B(s)
    require(m < n and m < z and ((z < n) if mixed else (n < z)), "active obstruction")
    l = bracket("limiting low period",low,lambda t:clock(t)-m)
    u = bracket("limiting high period",high,lambda t:clock(t)-(z if mixed else n))
    report("limiting midpoint",(l+u)/2,20)
    report("supremal radius",(u-l)/2,20)
    print("active:", "C and mixed B" if mixed else "C and A")


def mixed_example():
    m,n=clock(".14358"),clock(".14402")
    s=F(".1053")
    require(C(m)>s and A(n)>s and B(m,n)<s, "diagonal passes but mixed pair fails")
    report("mixed error threshold", B(m,n)/2, 18)
    # A decimal witness independent of exact contact identities.
    dm=F(".02581141687")
    for tick in (1,2):
        v=response(tick*F(".14358"), dm, 2*c)
        w=response(tick*F(".14402"), F(0), 3*c)
        require(-F(".10529") < v-w < F(".10529"), "direct strict overlap")
        report("shared reading "+str(tick),(v+w)/2,12)


def main():
    prove_box()
    root=switch()
    require(F(".1053") < root < F(".106"), "root range")
    optimum(F(".106"),".1438843397418535119296288",".1438886975982044755681532",False)
    optimum(F(".1053"),".1435747348659538453843017",".1440107366196764412604459",True)
    mixed_example()
    print("PASS: finite inequalities. See the reasoning in engineering.md.")


if __name__ == "__main__":
    main()
