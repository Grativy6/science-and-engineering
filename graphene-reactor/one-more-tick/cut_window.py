"""When may the supply fail? Exact inverse of the One More Tick budget."""
from fractions import Fraction as F
from itertools import product
from hold_up import Spec, FAST, SLOW, phases, until, require


def window(s, period=SLOW):
    """Return (earliest time in ms, included) or None over [start, tick two]."""
    seq = phases(s, period)
    last = 2 * s.interval * period
    charge, barrier, deficit = F(0), F(0), None
    for p in seq:
        charge += p.current * (p.end - p.start)
        head = s.initial - s.floor - p.current * s.resistance / 1000
        if head <= 0:
            barrier = p.end  # Must be entirely on mains, even for a fresh cap.
        else:
            d = charge - s.cap * s.retained * head
            deficit = d if deficit is None else max(deficit, d)
    if barrier > last:
        return None
    if deficit is None or deficit < 0:
        return barrier, True
    charge = F(0)
    for p in seq:
        after = charge + p.current * (p.end - p.start)
        if after >= deficit:
            edge = p.start + (deficit-charge) / p.current
            if edge >= last:
                return None
            return max(edge, barrier), barrier > edge
        charge = after
    raise ArithmeticError("charge inverse outside schedule")


def mark(s, period=SLOW):
    """First passing slider position in hundredths of a tick, or None."""
    result = window(s, period)
    if result is None:
        return None
    edge, included = result
    x = 100 * edge / (s.interval * period)
    return -(-x // 1) if included else x // 1 + 1


def check():
    checks = profiles = 0
    for period, cap, ohms, extra, interval in product(
        (FAST, SLOW), (20, 47, 100, 120, 150, 220, 2000),
        (0, F(".3"), 80), (F(".01"), F("40.01")), (20, 100, 400)
    ):
        s = Spec(interval=F(interval), cap=F(cap), resistance=F(ohms), extra=extra)
        g = period * s.interval
        region = window(s, period)
        first = mark(s, period)
        tests = {F(0), g, 2*g}
        if region:
            edge, included = region
            tests.update(edge + F(k, 10**8) for k in (-1,0,1))
            tests.update(g * F(first+k,100) for k in (-1,0))
        for t in tests:
            if not 0 <= t <= 2*g:
                continue
            expect = region is not None and (t>edge or t==edge and included)
            passes = until(s, t/g, period)[0] is None
            require(passes == expect, (s, t, region))
            if (100*t/g).denominator == 1:
                require(passes == (first is not None and 100*t/g >= first), "slider")
            checks += 1
        profiles += 1
    # A large series drop confined to the wait phases can be avoided by
    # keeping mains until tick two exactly. The inclusive endpoint matters.
    s = Spec(wait=F(100), resistance=F(10), cap=F(200))
    require(window(s) == (2*SLOW*s.interval, True) and mark(s)==200, "barrier")
    require(until(s,F(2))[0] is None and until(s,F("1.999999"))[0]=="wait2", "step")
    print("PASS", profiles, "profiles,", checks, "inverse comparisons plus step at tick 2.")
    s = Spec(cap=F(100))
    edge, included = window(s)
    require(not included and mark(s)==110, "first passing mark")
    print("100 uF at slow clock. Strict edge in ms after pulse start:", edge, float(edge))
    print("After tick one:", float(edge-SLOW*s.interval), "ms.")
    for m in [109,110]:
        print(m, "hundredths of gap:", until(s,F(m,100))[0] or "verified")


if __name__ == "__main__":
    check()
