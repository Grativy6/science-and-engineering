#!/usr/bin/env python3
"""Rational certificate for Three Contacts, a companion to Through the Detector.

Run with Python 3.9+. Standard library only. No grid over times or delays.
The mathematical argument in three-contacts.md explains why these bounds suffice.
This verifies the finite inequalities, not the logic of the proof itself.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def need(cond, what):
    if not cond:
        raise ArithmeticError(what)


@dataclass(frozen=True)
class I:
    lo: F
    hi: F

    def __post_init__(self):
        need(self.lo <= self.hi, "empty interval")

    def __add__(self, b):
        b = box(b)
        return I(self.lo + b.lo, self.hi + b.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, b):
        return self + -box(b)

    def __rsub__(self, b):
        return box(b) + -self

    def __mul__(self, b):
        b = box(b)
        v = [x*y for x, y in product((self.lo, self.hi), (b.lo, b.hi))]
        return I(min(v), max(v))

    __rmul__ = __mul__

    def __truediv__(self, b):
        b = box(b)
        need(b.lo > 0, "denominator must be positive")
        return self * I(1/b.hi, 1/b.lo)

    def __rtruediv__(self, b):
        return box(b) / self

    def __lt__(self, b):
        return self.hi < box(b).lo

    def __gt__(self, b):
        return box(b).hi < self.lo


def box(x):
    if isinstance(x, I):
        return x
    need(isinstance(x, (int, F, str)), "exact inputs only")
    return I(F(x), F(x))


def pos(x):
    return I(max(F(0), x.lo), max(F(0), x.hi))


@lru_cache(None)
def clock(t):
    """Outward rational bounds on exp(5t), for 0 <= t <= 1."""
    z = 5 * F(t)
    need(0 <= z <= 5, "Taylor range")
    term = total = F(1)
    for n in range(1, 81):
        term *= z/n
        total += term
    # The term of index 81 starts a tail with subsequent ratios <= z/82.
    top = total + (term*z/81)/(1-z/82)
    s = 10**54
    return I(F((total*s)//1, s), F(-((-top*s)//1), s))


def digits(q, n=19):
    # Formatting only. All inequalities use the rational endpoints directly.
    k = (q*10**n)//1
    return str(k//10**n) + "." + str(k % (10**n)).zfill(n)


def enclose_time(name, z, lower):
    t0 = F(lower)
    t1 = t0 + F(1, 10**len(lower.split('.')[1]))
    need(clock(t0) < z < clock(t1), name)
    print(f"  {lower} < {name} < {digits(t1, len(lower.split('.')[1]))}")


w, c = F(7,80), F(2,5)
a, L = clock(w), clock(F(2,25))
a3 = a*a*a
p, q, j = c*(2+a), c*(3-a), c*a3
f = q+j
K = f+j-p


def target(d):
    y = K/(c+d)
    xb = (j-d*y)/(c+d)
    xc = (2*c/p)*(a*L/(c-d)-y)
    return y, xb, xb-xc


def scaled(s, z, u):
    """Positive-part convolution, including the tail. Returns z times the reading."""
    return (s*pos(z-u) + (2-2*s)*(pos(z-a*u)-pos(z-a3*u))
            - s*pos(z-a3*a*u))


def gap(z, u, v):
    return (scaled(2*c, z, u)-scaled(3*c, z, v))/z


def fixed(m, e, spans, bound):
    """Every shifted change of rate, plus the interval endpoints."""
    m, e, cap = F(m), F(e), F(bound)
    u, v = clock(m), clock(e)
    knots = {d+i*w for i in (0,1,3,4) for d in (m,e)}
    worst = F(0)
    for left, right in spans:
        l, r = F(left), F(right)
        need(0 <= l < r <= 1, "fixed interval")
        for t in {l,r} | {k for k in knots if l < k < r}:
            g = gap(clock(t),u,v)
            worst = max(worst, g.hi, -g.lo)
    need(worst < cap < F(".106"), "fixed witness " + repr((m,e)))
    print("  delays", str(m), str(e), "max |gap| <", bound)


def verify():
    need(0 < q < p < j and K > 0 and 1 < a < L+1, "coefficient signs")
    d0 = F(".10602563433016802226950528503604054")
    d1 = F(".10602563433016802226950528503604056")
    need(0 < d0 < d1 < c, "root bracket")
    need(target(box(d0))[2] > 0 and target(box(d1))[2] < 0, "root signs")
    d = I(d0,d1)
    y, x, _ = target(d)
    b = (f-d*y)/p
    k = (q*L+(c-d)*y)/p
    print("Root bracket and sample times")
    print(" ",digits(d0/2,36),"< epsilon* <",digits(d1/2,36))
    enclose_time("first",x,".14392359476232258202")
    enclose_time("second",y,".28776726330673978432")
    enclose_time("M delay B",b,".02637860923380010154")
    enclose_time("M delay C",k,".07882514832483838292")

    # At the optimum, the first sample only uses first and middle pieces.
    # The second only uses middle and last pieces, with an interior kink.
    need(L < x < a3 and a*L < y < a3*a, "piece domains")
    need(1 < y/a3 < b < x/a < k < L, "three contact branches")
    need(-d < gap(x,box(1),box(1)) < 0, "A first coordinate")
    # Tight equalities are algebraic (see the proof). Also replay the digits
    # directly from the convolution as a redundant check on signs and inputs.
    for label,u,v in [('A',box(1),box(1)),('B',b,box(1)),('C',k,L)]:
        for z,goal in [(y,d)]+([] if label=='A' else [(x,-d)]):
            diff = gap(z,u,v)-goal
            need(-F('1e-31') < diff < F('1e-31'), label+" contact residual")
    print("Three contact branches and numerical residuals passed")

    print("Fixed witness checks")
    fixed('.034','0',[('.16','1')],'.103372')
    fixed('0','.0095',[('0','.20'),('.2975','1')],'.104705')
    fixed('.07','.08',[('0','.272')],'.105237')
    fixed('.08','.068',[('0','.102'),('.272','.2975')],'.105793')
    fixed('0','0',[('.102','.16')],'.103855')
    need(a3 < y < clock(F('.2975')) < a3*a, "A decreasing branch")
    need(-d < gap(clock(F('.2975')),box(1),box(1)) < d, "A endpoint")

    # All Y in the surviving rectangle, simultaneously. The bounds include
    # outward rounding on the endpoints of the full continuous range.
    left, right = clock(F('.102')), clock(F('.16'))
    Z = I(clock(F('.272')).lo,y.hi)
    B, C = (f-d*Z)/p, (q*L+(c-d)*Z)/p
    xb = (j-d*Z)/(c+d)
    xc = (2*c/p)*(a*L/(c-d)-Z)
    need(left < x < right and clock(F('.272')) < y, "optimum in rectangle")
    need(1 < B < C < L, "moving delays interior")
    need(a3 < Z < a3*a and Z < a3*B and a*L < Z, "second domains")
    need(L < left and right < a3 and a*B < xb and xb < a*C, "first domains")
    need(c-(c+d)*xb/right < 0, "B first negative")
    need(-c+(c-d)*xc/left < 0, "C first negative")
    need(2*c/p > d/(c+d), "strict comparison of slopes")
    print("Moving witness inequalities passed on the whole remaining rectangle")
    print("PASS. All strict bounds in three-contacts.md certified.")


if __name__ == "__main__":
    verify()
