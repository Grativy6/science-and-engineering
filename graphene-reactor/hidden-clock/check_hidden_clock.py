"""Hidden Clock. Verify the rational bounds in hidden-clock.md with Python 3.9+.
No packages, input files, floating-point comparisons or sampled clock grids.
"""
from fractions import Fraction as F
from math import isqrt
from functools import lru_cache
from dataclasses import dataclass


def need(truth, label):
    if not truth:
        raise ArithmeticError(label)


@dataclass(frozen=True)
class I:
    lo: F
    hi: F

    def __post_init__(self):
        need(self.lo <= self.hi, "reversed interval")

    def __add__(self, x):
        x = point(x)
        return I(self.lo+x.lo, self.hi+x.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, x):
        return self + (-point(x))

    def __rsub__(self, x):
        return point(x) + (-self)

    def __mul__(self, x):
        x = point(x)
        products = [a*b for a in (self.lo, self.hi) for b in (x.lo, x.hi)]
        return I(min(products), max(products))

    __rmul__ = __mul__

    def __truediv__(self, x):
        x = point(x)
        need(x.lo > 0, "denominator")
        return self * I(1/x.hi, 1/x.lo)

    def __rtruediv__(self, x):
        return point(x) / self

    def __lt__(self, x):
        return self.hi < point(x).lo

    def __gt__(self, x):
        return self.lo > point(x).hi


def point(x):
    if isinstance(x, I):
        return x
    need(isinstance(x, (int, F, str)), "use rational data")
    return I(F(x), F(x))


def span(left, right):
    return I(point(left).lo, point(right).hi)


SCALE = 10**52


def sqrt(x):
    x = point(x)
    need(x.lo > 0, "radicand")
    def down(t):
        return isqrt(t.numerator * SCALE**2 // t.denominator)
    return I(F(down(x.lo), SCALE), F(down(x.hi)+1, SCALE))


@lru_cache(None)
def clock(t):
    # exp(5t), 0 <= t <= 1. Reduce by 16, use the exponential series
    # through degree 39 and bound the tail by a geometric series.
    z = F(t)*5/16
    need(0 <= z <= F(5,16), "time range")
    total = term = F(1)
    for n in range(1,40):
        term *= z/n
        total += term
    top = total+term*z/40/(1-z/41)
    l, r = (total*SCALE)//1, -((-top*SCALE)//1)
    for _ in range(4):
        l, r = l*l//SCALE, -((-r*r)//SCALE)
    return I(F(l,SCALE), F(r,SCALE))


def digits(x, n=24):
    k = x*10**n//1
    return str(k//10**n)+"."+str(k % 10**n).zfill(n)


def bracket_time(tag, coord, start):
    left = F(start)
    n = len(start.split('.')[1])
    right = left+F(1,10**n)
    need(clock(left) < coord < clock(right), tag)
    print(" ",tag,"in ("+digits(left,n)+", "+digits(right,n)+")")


w, dmax, c = F(7,80), F(2,25), F(2,5)
a, L = clock(w), clock(dmax)
p, q, j = c*(2+a), c*(3-a), c*a*a*a
f, K, h = q+j, q+2*j-p, p/(2*c)
smin, smax = F(".1056"), F(".106")
xl, xr = clock(".1437"), clock(".14397")


def A(x,z):
    return (j-p)/(x*x)+f/(z*z)-c


def B(x,z):
    return (x*f/(z*z)-q/z-c)/(1+x)


def C(x,z):
    return c-L*(3*c*h/z-q*x/(z*z))/(x+h)


def limits(s):
    low = (sqrt(h*h+4*a*L/(c-s))-h)/2
    known = sqrt(K/(c+s))
    mixed = 2*low*f/(q+sqrt(q*q+4*low*f*(c+s+s*low)))
    return low, known, mixed


def residue(s):
    low, high, _ = limits(s)
    return low*(f*(c+s)/K-s)-q/high-c-s


def read(t, delay, outer):
    # Independent recurrence by constant-rate slices.
    elapsed, y = F(t)-F(delay), point(0)
    for length, rate in ((w, outer), (2*w, 2-outer), (w, outer), (1, 0)):
        if elapsed <= 0:
            break
        y = rate+(y-rate)/clock(min(length, elapsed))
        elapsed -= length
    return y


def outer_band(left, right, m, e, bound):
    left, right, m, e, bound = map(F, (left,right,m,e,bound))
    need(0 <= m <= dmax and 0 <= e <= dmax, "outer delays")
    knots = {left, right} | {d+i*w for d in (m,e) for i in (0,1,3,4)
                             if left < d+i*w < right}
    for t in knots:
        diff = read(t,m,2*c)-read(t,e,3*c)
        need(-bound < diff < bound < smin, "outer band")


def verify():
    need(0 < q < p < j and 1 < h and K > 0, "signs")
    outer_band('0','.272','.07','.08','.105237')
    outer_band('.16','1','.034','0','.103372')
    l, r = clock('.136'), clock('.16')
    need(L < l < xl < xr < r < a*a*a, "first pieces")
    need(a*L < l*l and a*a*a < l*l and r*r < a*a*a*a, "second pieces")
    def uC(x):
        return (q*L+a*L*x/(x+h))/p
    need(1 < uC(l) < uC(xl) < L, "early C delay")
    need(xl < a*uC(l) and xl*xl < a*a*a*uC(l), "early C pieces")
    need(0 < C(l,l) < C(xl,xl) < smin, "early C gap")
    need(0 < A(r,r) < A(xr,xr) < smin, "late A gap")
    need(-smin < c-(p-q)/xr < c-(p-q)/r < smin, "late A first")
    print("Outside periods excluded, including all shifted knots.")

    X = Z = span(xl, xr)
    need(a < X < a*L and a*a*a < X*X < a*a*a*a, "local pieces")
    need(3*c*h*Z-2*q*X > 0 and 2*f*X-q*Z > 0, "clock monotonicity")
    lo, hi = F('.10557'), F('.10620')
    need(lo < A(xr,xr) and lo < B(xl,xr) and lo < C(xl,xl), "gap lower")
    need(C(xr,xr) < hi, "gap upper")
    r = span(lo,hi)
    b = X*X*(f/(Z*Z)-r)/p
    k = X*X*(c-r+q*L/(Z*Z))/p
    need(1 < X*X/(a*a*a) < b < X/a < k < L, "B and C witness pieces")
    need(-lo < c-p/X+q/Z < 0, "A first")
    # B and C choose opposite lines in the decoder.
    t0 = 2*c-q/Z-r
    t1 = 3*c-3*c*L/Z-r
    need(h*(2*c-t0) < 3*c-t0 and h*(2*c-t1) > 3*c-t1, "line ordering")
    print("All pieces, comparison lines and monotonicities hold on the full square.")

    low, high, _ = limits(smax)
    wideL, wideH, wideG = limits(smin)
    need(xl < wideL < low < high < wideH < xr, "all windows inside")
    need(wideL < wideG < wideH, "mixed cap active at lower noise")
    need(j-sqrt(K*(c+smax))-smax*K/(c+smax) > 0, "diagonal B")
    s = span(smin,smax)
    need(f/(Z*Z)-s > 0, "mixed cap denominator")
    dx = a*L/((c-s)*(c-s)*(2*X+h))
    derivative = dx*(f*(c+s)/K-s)+X*(f/K-1)-q*Z/(2*K)-1
    need(derivative > F('.395'), "transition uniqueness")
    left = F('.05282760499863892511826029704967')
    right = left + F(1,10**32)
    need(smin < 2*left < 2*right < smax and residue(2*left) < 0 < residue(2*right),
         "transition root")
    print("Transition error in ("+digits(left,32)+", "+digits(right,32)+")")
    for err, l, r, starts in [
        ('.053', low, high, ['.1438843397418535119296288','.1438886975982044755681532',
                              '.1438865186700289937488910','.0000021789281754818192621']),
        ('.0528', wideL, wideG, ['.1437073420225095538015245','.1439652263694758827211083',
                                  '.1438362841959927182613164','.0001289421734831644597918'])]:
        print("Error",err)
        for tag, coord, start in zip(("low","high","dial","radius"),(l,r,sqrt(l*r),sqrt(r/l)),starts):
            bracket_time(tag, coord, start)
    need(B(low,high) > smax and limits(smax)[2] > high, "hidden B slack")
    need(low < clock('.143885') < clock('.143888') < high, "four grid settings")
    need(low < clock('.1438844') < clock('.1438886') < high, "rounded safe dial")

    # Interior counterexample at epsilon .0528, no equality or tolerances.
    m, e = F('.143708'), F('.143967')
    need(wideL < clock(m) < clock(e) < wideH and B(clock(m),clock(e)) < smin,
         "revealed vs hidden")
    for i in (1,2):
        u = read(i*m,'.026038',2*c)
        v = read(i*e,0,3*c)
        obs = F(('.464612','.762990')[i-1])
        for reading in (u,v):
            need(-smin/2 < reading-obs < smin/2, "same observation")
    print("Interior mixed-clock example verified.")

    # Lower bound on the number of fixed linear tests at epsilon .053.
    t, eps = F('.143886'), smax/2
    need(low < clock(t) < high, "interior test clock")
    for lag,outer,direction in [('.03',2*c,1),('0',3*c,-1)]:
        x = read(t,lag,outer)+direction*eps
        y = read(2*t,lag,outer)-direction*eps
        need(y < 2*c+(j-p)/(high*high)-eps, "below A")
        need(y < 3*c-h*(2*c-x+eps)/low-eps, "below C")
        midline = 3*c-(3*c-x+eps)/low-eps
        need(direction*(y-midline) > 0, "opposite B sides")
    print("Two-line obstruction verified. PASS.")


if __name__ == '__main__':
    verify()
