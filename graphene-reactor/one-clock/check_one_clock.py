"""Exact finite checks for One Clock. Run python -B check_one_clock.py.

Python 3.9+, standard library. See one-clock.md for the deductions. Time is
in pulse intervals and the noise is a closed box on the two readings.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def require(test, name):
    if not test:
        raise ArithmeticError(name)


@dataclass(frozen=True)
class Box:
    lo: F
    hi: F

    def __post_init__(self):
        require(self.lo <= self.hi, "reversed endpoints")

    def __add__(self, other):
        b = box(other)
        return Box(self.lo+b.lo, self.hi+b.hi)

    __radd__ = __add__

    def __neg__(self):
        return Box(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-box(other))

    def __rsub__(self, other):
        return box(other) + (-self)

    def __mul__(self, other):
        b = box(other)
        v = [x*y for x,y in product((self.lo,self.hi), (b.lo,b.hi))]
        return Box(min(v), max(v))

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = box(other)
        require(b.lo > 0, "nonpositive divisor")
        return self * Box(1/b.hi, 1/b.lo)

    def __rtruediv__(self, other):
        return box(other)/self

    def __lt__(self, other):
        return self.hi < box(other).lo

    def __gt__(self, other):
        return self.lo > box(other).hi


def box(t):
    if isinstance(t, Box):
        return t
    require(isinstance(t, (str, int, F)), "use exact inputs")
    return Box(F(t), F(t))


def span(x,y):
    return Box(box(x).lo, box(y).hi)


@lru_cache(None)
def clock(t):
    # exp(5t) = exp(5t/16)^16. Enclose the small exponential using
    # 40 Taylor terms and a geometric bound, then square four times.
    z = F(t)*5/16
    require(0 <= z <= F(5,16), "exponential domain")
    term = total = F(1)
    for n in range(1,40):
        term *= z/n
        total += term
    upper = total + term*z/40/(1-z/41)
    scale = 10**54
    low = (total*scale)//1
    high = -((-upper*scale)//1)
    for _ in range(4):
        low,high = low*low//scale, -((-high*high)//scale)
    return Box(F(low,scale),F(high,scale))


w, limit, c = F(7,80), F(2,25), F(2,5)
a, L = clock(w), clock(limit)
a3 = a*a*a
p, q, j = c*(2+a), c*(3-a), c*a3
f, K, h = q+j, q+2*j-p, p/(2*c)


def A(x):
    return K/(x*x)-c


def C(x):
    return c-a*L/(x*(x+h))


def uC(x):
    return (q*L+a*L*x/(x+h))/p


def response(t, lag, outer):
    # Advance through constant-rate pieces by the exact relaxation law.
    # This recurrence is independent of the exponential-coordinate formulas.
    rem, y = t-lag, box(0)
    for duration,rate in ((w,outer),(2*w,2-outer),(w,outer),(1,0)):
        if rem <= 0:
            break
        y = rate+(y-rate)/clock(min(rem,duration))
        rem -= duration
    return y


def exclude(left,right,m,e,cap):
    l,r,m,e,cap = map(F, (left,right,m,e,cap))
    require(0 <= m <= limit and 0 <= e <= limit and 0 <= l < r <= 1, "tail domain")
    knots = {l,r} | {s+i*w for s in (m,e) for i in (0,1,3,4) if l < s+i*w < r}
    for t in knots:
        gap = response(t,m,2*c) - response(t,e,3*c)
        require(-cap < gap < cap < F(".106"), "outer witness")
    print("Outside span",l,r,"knots",len(knots),"absolute difference below",cap)


def bracket(name, lower, test):
    """Verify two supplied rational endpoints have opposite strict signs."""
    l = F(lower)
    n = len(lower.partition(".")[2])
    u = l + F(1,10**n)
    require(test(l) < 0 < test(u), name)
    print(name,"in ("+lower+", "+digits(u,n)+")")
    return Box(l,u)


def digits(x,n):
    v = x*10**n//1
    return str(v//10**n)+"."+str(v%10**n).zfill(n)


def report(name, z, n):
    lo = digits(z.lo,n)
    require(F(lo) < z < F(lo)+F(1,10**n), name)
    print(name,"starts with",lo)


def free_equation(d):
    # Three Contacts, section 2. Increasing X_C minus decreasing X_B.
    y = K/(c+d)
    return (a*L/(c-d)-y)/h - (j-d*y)/(c+d)


def verify():
    require(0 < q < p < j and K > 0 and h > 0, "signs")
    exclude("0",".272",".07",".08",".105237")
    exclude(".16","1",".034","0",".103372")
    # Check two signed branches over a full period interval, not a grid.
    xl,xr = clock(".136"),clock(".16")
    ul,ur = clock(".14386"),clock(".14391")
    require(L < xl < ul < ur < xr < a3, "first-time range")
    require(a*L < xl*xl and a3 < xl*xl and xr*xr < a*a3, "second-time range")
    require(1 < uC(xl) < uC(ur) < L, "C admissible on left")
    require(ur < a*uC(xl) and ur*ur < a3*uC(xl), "C first then middle")
    require(C(xl) > 0, "signed C positive")
    require(a < ul and A(xr) > 0, "A middle then last")
    require(-A(xr) < c-(p-q)/ul < c-(p-q)/xr < A(xr), "A dominated first gap")

    root = bracket("T", ".14388735275586671804398833771",
                   lambda t:C(clock(t))-A(clock(t)))
    x = span(clock(root.lo),clock(root.hi))
    y = x*x
    d = A(x)
    require(ul < x < ur and F(".106") < d < F(".106007"), "inside")
    require(-F("1e-26") < d-C(x) < F("1e-26"), "root residual")
    require(-F("1e-25") < (2*c*y-K)*(x+h)-a*L*x < F("1e-25"), "cubic")
    report("second time",2*root,24)
    report("clock threshold",d/2,24)
    free = bracket("free gap", ".1060256343301680222695052850360405",free_equation)
    report("cost",(free-d)/2,24)
    report("relative cost in percent",100*(free-d)/free,17)
    bracket("C middle-pulse delay", ".0788370704469440027802498",
            lambda t:clock(t)-uC(x))

    # Entire local envelope, using d(t) <= d(T*) by monotonicity.
    X = span(ul,ur)
    Y = X*X
    r = span(".10588",".106007")
    require(r.lo < A(ur) and r.lo < C(ul) and d < r.hi, "local gap range")
    b = (f-r*Y)/p
    k = (q*L+(c-r)*Y)/p
    require(L < X < a3 and a*L < Y < a*a3, "local pieces")
    require(1 < Y/a3 < b < X/a < k < L, "endpoint regimes")
    require(j-r*Y-(c+r)*X > 0, "B strict across local box")
    print("All delay inequalities hold on [0.14386,0.14391]. B is slack.")

    target = F(".106")
    l = bracket("lower open end at 0.053", ".1438843397418535119296288",
                lambda t:C(clock(t))-target)
    u = bracket("upper open end at 0.053", ".1438886975982044755681532",
                lambda t:target-A(clock(t)))
    require(F(".14386") < l < root < u < F(".14391"), "window")
    ticks = [n for n in range(143880,143901) if l < F(n,10**6) < u]
    require(ticks == [143885,143886,143887,143888], "decimal ticks")
    require(F(".14388") < l and u < F(".14389"), "five decimal exclusion")
    require(C(clock(".143887")) > A(clock(".143888")), "best six-place tick")
    require(C(clock(".143887")) < A(clock(".143887")), "left of optimum")
    print("Six-place periods at 0.053:",ticks,"millionths. Best 143887.")
    print("PASS. Finite inequalities only. See one-clock.md for the proof.")


if __name__ == "__main__":
    verify()
