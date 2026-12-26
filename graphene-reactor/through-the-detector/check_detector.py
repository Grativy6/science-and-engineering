"""Check the two-reading argument, or try a new pair of sample times.

Python 3.9+ with the standard library. Does not load the HTML or use the network.
The fixed theorem inequalities use rational enclosures. The freely selected
sample times and thermal reconstruction are separate numerical calculations.
"""
import argparse
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import combinations, product
from math import exp, factorial, isfinite, log


def require(ok, why):
    if not ok:
        raise ArithmeticError(why)


@dataclass(frozen=True)
class Interval:
    lower: F
    upper: F

    def __add__(self, other):
        b = box(other)
        return Interval(self.lower + b.lower, self.upper + b.upper)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.upper, -self.lower)

    def __sub__(self, other):
        return self + (-box(other))

    def __rsub__(self, other):
        return box(other) + (-self)

    def __mul__(self, other):
        b = box(other)
        ends = [x*y for x, y in product((self.lower, self.upper), (b.lower, b.upper))]
        return Interval(min(ends), max(ends))

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = box(other)
        require(b.lower > 0, "division requires a positive interval")
        return self * Interval(1/b.upper, 1/b.lower)


def box(x):
    return x if isinstance(x, Interval) else Interval(F(x), F(x))


def decay(t):
    # tau = 1/5. Derivative magnitude at most one along the Taylor remainder.
    z = 5 * F(t)
    require(0 <= z <= F(7, 4), "Taylor argument outside stated domain")
    value = sum((-z)**k / factorial(k) for k in range(33))
    error = z**33 / factorial(33)
    return Interval(value-error, value+error)


def certify():
    w, limit = F(7, 80), F(2, 25)
    middle, ends = F(4, 5), F(6, 5)

    def read(s, t):
        require(0 <= t <= 4*w, "expected time inside arrival")
        y = box(0)
        for i, level in enumerate((s, 2-s, 2-s, s)):
            dt = min(max(F(0), t-i*w), w)
            y = level + (y-level)*decay(dt)
        return y

    knots = sorted({j*w + shift for j in range(5) for shift in (0, limit)
                    if limit <= j*w+shift <= 4*w})
    require(len(knots) == 8, "missing breakpoints")
    for t in knots:
        a = read(middle, t) - read(ends, t-limit)
        b = read(ends, t) - read(middle, t-limit)
        require(min(a.lower, b.lower) > F(9, 1000), "one-time overlap")
    m, e = read(middle, 4*w), read(ends, 4*w)
    require(read(ends, F(3, 10)).upper < m.lower and m.upper < e.lower,
            "overlap from 0.35 to 0.38")
    require((e*decay(F(3, 100))).upper < m.lower, "delay for coincident tails")

    a = decay(w)
    k = a*(a-F(1, 3))
    k_m = a*(a+F(1, 2))
    require(0 < k.lower and k.upper < k_m.lower, "separator slopes")
    p = read(middle, w-limit)
    gap = read(middle, 3*w-limit) - k*p - (middle-k*ends)
    critical = gap/(2*(1+k))
    require(F("0.02749075") < critical.lower < critical.upper < F("0.02749076"),
            "margin enclosure")
    p_e = p+2*critical
    require(read(ends, w-limit).upper < p_e.lower and p_e.upper < read(ends, w).lower,
            "the proposed touching point must be attainable")
    print("Rational checks passed: 8 knots, end overlap, common tail and sharp margin.")
    print("For tau=0.2 and times 0.0875, 0.2625: 0.02749075 < critical error < 0.02749076")
    return float(critical.lower)


W = 0.0875
LIMIT = 0.08
MENU = (.025, .05, W, .125, .175, .21, .2625, .31, .35, .4, .45, .55, .70, 1.0)


def read_at(x, time, tau, delay):
    """Convolve the rate with an exponential directly, one slice at a time."""
    t = time-delay
    y = 0.0
    for i, share in enumerate((x, .5-x, .5-x, x)):
        left, right = i*W, min(t, (i+1)*W)
        if right > left:
            y += 4*share*(exp((right-t)/tau)-exp((left-t)/tau))
    return y


def segments(x, times, tau):
    # Between rate changes both coordinates are affine in exp(delay/tau).
    knots = sorted({0., LIMIT} | {t-i*W for i in range(5) for t in times
                                  if 0 < t-i*W < LIMIT})
    points = [tuple(read_at(x, t, tau, d) for t in times) for d in knots]
    return list(zip(points, points[1:]))


def separation(a, b):
    # The difference of the two segments is a parallelogram. Test it against
    # a square centered on zero along the normals of both shapes. A line or
    # point is allowed as a degenerate parallelogram.
    normals = [(1., 0.), (0., 1.)]
    for ((x, y), (u, v)) in (a, b):
        normals.append((y-v, u-x))
    error = 0.
    for x, y in normals:
        norm = abs(x)+abs(y)
        if not norm:
            continue
        l, h = sorted(x*u+y*v for u, v in a)
        m, n = sorted(x*u+y*v for u, v in b)
        error = max(error, (l-n)/(2*norm), (m-h)/(2*norm))
    return error


def margin(times, tau):
    """Half the minimum infinity distance over independent allowed delays."""
    return min(separation(a, b) for a in segments(.2, times, tau)
               for b in segments(.3, times, tau))


def event_maximum(speed, outer_tenths):
    """Reconstruct the hottest point in The Second Pass with no heat sharing.

    On the event grid the shadow edges travel one eighth of a degree per
    tick. Test illuminated segments between rate changes using Decimal.
    """
    ticks = speed*8
    size = ticks*7//80
    require(size*80 == ticks*7, "quarter length")
    angles = {(j*ticks + k*size + edge) % 2880 for j in range(12)
              for k in range(5) for edge in (-1200, 1200)}
    lam = Decimal(2).ln()/3
    peak = Decimal(0)
    witness = None
    x = outer_tenths

    def cool(n):
        return (-lam*n/ticks).exp()

    for angle in angles:
        last = 0
        heat = dose = Decimal(0)
        for j in range(12):
            for k, share in enumerate((x, 5-x, 5-x, x)):
                start = j*ticks + k*size
                rate = Decimal(share)*ticks/(100*size)
                left = None
                for i in range(start, start+size+1):
                    on = i < start+size and abs((2*angle-2*i-1+2880) % 5760-2880) < 2400
                    if on and left is None:
                        left = i
                    if not on and left is not None:
                        heat = heat*cool(i-last)+rate*(1-cool(i-left))/lam
                        dose += rate*(i-left)/ticks
                        peak = max(heat, peak)
                        last, left = i, None
        require(abs(dose-1) < Decimal("1e-55"), "equal local dose")
        if angle == 210*8:
            witness = heat*cool(11*ticks+4*size-last)
    require(witness is not None and abs(witness-peak) < Decimal("1e-55"),
            "common thermal witness")
    return peak


def thermal_check():
    with localcontext() as ctx:
        ctx.prec = 65
        g0, g1 = [event_maximum(150, x)-event_maximum(60, x) for x in (2, 3)]
        require(g0 > 0 > g1, "thermal ordering")
        x = Decimal(".2")+Decimal(".1")*g0/(g0-g1)
        print(f"Independent wall calculation: thermal tie at outer share x = {x:.12f}")
        return float(x)


def holdout_check():
    # Project in the opposite direction to the browser. At each fixed x the
    # two samples are affine in exp(delay/tau). Intersect the allowed ranges.
    tests = [
        (.137, (.42204529778582484, .7665620982555306), (.268926834432855, .2890651398735479)),
        (.243, (.09096344060628296, .5439185783393105), (.22984363934830915, .2991491208580862)),
    ]
    count = 0
    for tau, values, bounds in tests:
        a = exp(-W/tau)
        probes = [i/100000 for i in range(20000, 30001)]
        probes.extend(edge+eps for edge in bounds for eps in (-1e-8, 1e-8))
        for x in probes:
            s, v = 4*x, 2-4*x
            lower, upper = 1., exp(LIMIT/tau)
            for obs, (m, c) in zip(values, [(-s*a, s), ((s*(1-a)-v)*a*a, v)]):
                if abs(m) < 1e-14:
                    if abs(obs-c) > .02:
                        lower, upper = 1., 0.
                    continue
                left, right = sorted((obs+r-c)/m for r in (-.02, .02))
                lower, upper = max(lower, left), min(upper, right)
            require((lower <= upper) == (bounds[0] <= x <= bounds[1]), "holdout membership")
            count += 1
    print(f"Blind trials: {count} membership checks passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tau", type=float, default=.2, help="response time (0.01 to 3.2)")
    parser.add_argument("--pair", type=float, nargs=2, default=(W, .2625),
                        metavar=("T1", "T2"), help="sample times in [0, 1]")
    parser.add_argument("--error", type=float, default=.02, help="absolute error per sample")
    opt = parser.parse_args()
    if not .01 <= opt.tau <= 3.2 or not all(0 <= t <= 1 for t in opt.pair):
        parser.error("use 0.01 <= tau <= 3.2 and times in [0, 1]")
    if not isfinite(opt.error) or opt.error < 0:
        parser.error("use a finite nonnegative error")
    bound = certify()
    require(abs(margin((W, 3*W), .2)-bound) < 1e-12, "two methods disagree")
    thermal_check()
    holdout_check()
    best, when = max((margin(pair, opt.tau), pair) for pair in combinations(MENU, 2))
    print(f"Best among 91 pairs at tau={opt.tau:g}: {when}, critical error {best:.10f}")
    chosen = margin(opt.pair, opt.tau)
    print(f"Your pair {tuple(opt.pair)}: critical error {chosen:.10f}")
    verdict = "separate" if opt.error+1e-12 < chosen else "overlap or numerical boundary"
    print(f"At absolute error {opt.error:g}: {verdict}")


if __name__ == "__main__":
    main()
