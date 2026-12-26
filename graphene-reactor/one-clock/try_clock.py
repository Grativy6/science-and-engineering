"""Numerical probe for one or two specified periods. Standard library only.

This reuses the segment method from Through the Detector. A period is fixed
within each explanation. Only the two delays are optimized here. A separated
answer does not cover other candidate periods in a hidden range.
"""
import argparse
import json
from math import exp, isfinite

W = 7/80
LIMIT = .08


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


def probe(period_m, period_e, error):
    if not (0 < period_m <= .5 and 0 < period_e <= .5):
        raise ValueError("use periods in (0, 0.5]")
    if not isfinite(error) or error < 0:
        raise ValueError("use a finite nonnegative error")
    tm = (period_m, 2*period_m)
    te = (period_e, 2*period_e)
    middle = segments(.2, tm, .2)
    ends = segments(.3, te, .2)
    threshold = min(separation(a, b) for a in middle for b in ends)
    verdict = "numerical boundary" if abs(error-threshold) <= 1e-12 else (
        "separate" if error < threshold else "overlap")
    return dict(middleTimes=tm, endsTimes=te, criticalError=threshold,
                error=error, verdict=verdict, synthetic=True,
                scope="Only these two specified periods, all allowed delays")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("middle", type=float, nargs="?", default=.14388735275586672)
    parser.add_argument("ends", type=float, nargs="?", help="defaults to the same period")
    parser.add_argument("--error", type=float, default=.053)
    args = parser.parse_args()
    try:
        report = probe(args.middle, args.middle if args.ends is None else args.ends, args.error)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
