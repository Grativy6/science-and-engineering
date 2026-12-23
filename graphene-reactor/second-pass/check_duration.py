"""Standard-library checks for The Second Pass. Run with Python 3.9+.

The browser finds where the illuminated arcs enter and leave a point.
This implementation reconstructs the complementary moving shadow instead.
Temperature is never inferred. All values are relative heat indices.
"""
import argparse
import math

PROFILES = {
    "flat": (0.25, 0.25, 0.25, 0.25),
    "middle": (0.20, 0.30, 0.30, 0.20),
    "ends": (0.30, 0.20, 0.20, 0.30),
}
TOL = 1e-10


def require(condition, why):
    if not condition:
        raise ArithmeticError(why)


def tie_duration(h):
    rate = math.log(2) / h
    return math.log1p((1 + math.exp(-rate)) * math.expm1(rate / 5)) / rate


def rectangle(h, d):
    """Predicted point maxima for speeds 60 and 150, from duration.md."""
    rate = math.log(2) / h
    q = math.exp(-rate)
    s = math.fsum(q**i for i in range(12))
    retained = math.expm1(rate * min(d, 0.2)) / math.expm1(rate * d)
    scale = -math.expm1(-rate * d) / (10 * rate * d)
    return (scale * (s - q**11 - q**5),
            scale * (s - q**11 - retained * q**6 - (1 - retained) * q**4))


def shadow_peak(step, h, d, shares=(1.0,)):
    """Check the full time history at the footprint's angular breakpoints.

    A shadow center travels at most 60 degrees per window here. The nearest
    periodic copy at the slice midpoint is the only one that could overlap.
    A local heat maximum in a constant rate segment is at one of its ends.
    The initial value is zero and a dark segment can only lower it.
    """
    require(step in (60, 150) and 0 < d <= 0.4, "outside shadow check")
    require(all(f > 0 for f in shares) and abs(sum(shares)-1) < TOL, "invalid shares")
    lam = math.log(2) / h
    dt = d / len(shares)
    half_shadow = 30 / step
    rates = [f / (10 * dt) for f in shares]
    angles = {(step * (j + k * dt) + side) % 360 for j in range(12)
              for k in range(len(shares)+1) for side in (-150, 150)}
    peak = 0.0
    for x in angles:
        heat = dose = last = 0.0
        for j in range(12):
            for k, rate in enumerate(rates):
                start = j + k * dt
                stop = j + (k+1) * dt
                mid = (start+stop) / 2
                delta = (x - (180 + step * mid) + 180) % 360 - 180
                center = mid + delta / step
                first_end = min(stop, max(start, center - half_shadow))
                last_start = min(stop, max(start, center + half_shadow))
                for a, b in ((start, first_end), (last_start, stop)):
                    if b <= a:
                        continue
                    heat *= math.exp(-lam * (b - last))
                    heat += rate * (-math.expm1(-lam * (b-a))) / lam
                    dose += rate * (b-a)
                    peak = max(peak, heat)
                    last = b
        require(abs(dose-1) < TOL, f"dose mismatch at {step}, {x}")
    return peak


def check_grid():
    worst = 0.0
    count = 0
    for i in range(8, 321):
        h = i / 16
        root = tie_duration(h)
        require(0.2 < root < 0.4, "root outside bracket")
        eps = min(0.002, (root-.2)/2, (.4-root)/2)
        for sign, d in [(-1, root-eps), (0, root), (1, root+eps)]:
            peaks = [shadow_peak(step, h, d) for step in (60, 150)]
            err = max(abs(a-b) for a, b in zip(peaks, rectangle(h, d)))
            require(err < TOL, f"peak mismatch at h={h} d={d}")
            worst = max(worst, err)
            gap = peaks[1] - peaks[0]
            require(abs(gap) < TOL if sign == 0 else sign * gap < -TOL,
                    f"sign mismatch at h={h} d={d}")
            count += len(peaks)
    require(count == 1878, "grid incomplete")
    print(f"313 half-lives, {count} peak checks, maximum discrepancy {worst:.3g}")


def check_shapes():
    print("35% window, half-life 3. Positive gap favors 60 degrees.")
    for name, shares in PROFILES.items():
        mean = sum(share * (i+.5) * .35/4 for i, share in enumerate(shares))
        require(abs(mean-.175) < TOL, "profile mean mismatch")
        a, b = (shadow_peak(v, 3, .35, shares) for v in (60, 150))
        require((b-a < -TOL) if name == "ends" else (b-a > TOL), name)
        print(f"{name:7} 60 deg {a:.9f}  150 deg {b:.9f}  gap {b-a:+.9f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--half-life", type=float, default=3,
                        help="show the predicted tie for this half-life in intervals (0.5 to 20)")
    h = parser.parse_args().half_life
    if not .5 <= h <= 20:
        parser.error("use a half-life from 0.5 through 20")
    root = tie_duration(h)
    a, b = (shadow_peak(v, h, root) for v in (60, 150))
    require(abs(a-b) < TOL, "chosen tie did not reproduce")
    print(f"h = {h:g}  tie at {root:.12f} interval  peak {a:.9f}")
    check_grid()
    check_shapes()


if __name__ == "__main__":
    main()
