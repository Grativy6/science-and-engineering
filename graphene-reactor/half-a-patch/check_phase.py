"""Replay the Forge half-patch experiment. Run with python3 check_phase.py.

The numerical side clips the actual plume against sectors after every pulse.
The comparison side uses the equations in the-middle.md. Standard library only.
"""
from functools import lru_cache
from math import fsum

TOL = 1e-11
STEPS = range(-150, 181, 30)  # One representative of each of the 12 advances.
FEASIBLE = {-150, -60, -30, 30, 60, 150}


@lru_cache(maxsize=4096)
def deposits(n, center):
    """Unit pulse on a 300-degree arc. Measure from sector A's left edge."""
    pitch = 360 / n
    start = (center - 150 + pitch / 2) % 360
    end = start + 300
    arcs = [(start, min(end, 360))]
    if end > 360:
        arcs.append((0, end - 360))
    row = []
    for i in range(n):
        left, right = i * pitch, (i + 1) * pitch
        width = sum(max(0, min(right, hi) - max(left, lo)) for lo, hi in arcs)
        row.append(width / 300)
    if abs(fsum(row) - 1) > TOL:
        raise ArithmeticError("Pulse mass did not sum to one")
    return row


def replay(n, phase, advance, q):
    heat, dose, peak = [0.] * n, [0.] * n, 0.
    for pulse in range(12):
        center = phase + (pulse * advance) % 360
        for i, hit in enumerate(deposits(n, center)):
            dose[i] += hit
            heat[i] = q * heat[i] + hit
            peak = max(peak, heat[i])
    # Compare heat and cumulative dose per original 30-degree area.
    scale = n / 12
    equal = all(abs(d * scale - 1) <= TOL for d in dose)
    return equal, peak * scale, [v * scale for v in heat]


def events(q):
    A, B = q**4 - q**6, q - q**11
    best = 15 * (B - A) / (B + A)
    cross = 15 - 30 * q**4 / fsum(q**j for j in range(10))
    reverse = 15 * (1 - q) / (1 + q)
    return best, cross, reverse


def check(n, phase, q):
    best, cross, reverse = events(q)
    total = fsum(q**j for j in range(12))
    p60 = (total - q**11 - q**5) / 10
    a, b = 0.5 + phase / 30, 0.5 - phase / 30
    G = (total - q**11 - a*q**4 - b*q**6) / 10
    H = (total - q**6 - a*q**11 - b*q) / 10
    revG = (total - q**11 - b*q**4 - a*q**6) / 10
    peaks, errors = {}, []
    for step in STEPS:
        valid, peak, terminal = replay(n, phase, step, q)
        if valid != (step in FEASIBLE):
            raise ArithmeticError(("Equal dose", n, phase, step, q))
        if not valid:
            continue
        peaks[step] = peak
        errors.append(abs(peak - max(terminal)))
        if abs(step) == 60:
            errors.append(abs(peak - p60))
            if n == 12:
                errors.append(abs(terminal[6] - p60))
        elif n == 24:
            age = 6 if abs(step) == 150 else 10
            errors.append(abs(peak - (total - q**11 - q**age) / 10))
        elif step == 150:
            errors.extend([abs(terminal[6] - G), abs(terminal[7] - H),
                           abs(peak - max(G, H))])
        elif step == -150:
            errors.extend([abs(terminal[6] - revG), abs(peak - revG)])
        if abs(step) == 30 and peak <= p60:
            raise ArithmeticError(("Unexpected 30-degree result", n, phase, step, q))

    if n == 12:
        if phase == best:
            errors.append(abs(G - H))
        if phase == reverse:
            errors.append(abs(peaks[-150] - peaks[60]))
        if phase == cross:
            errors.append(abs(peaks[150] - peaks[60]))
    expected = {-60, 60}
    if n == 12 and phase <= cross:
        expected = {150} if phase < cross else {-60, 60, 150}
        if phase == 0:
            expected.add(-150)
    winners = {s for s, value in peaks.items() if value <= min(peaks.values()) + TOL}
    if winners != expected or max(errors) > TOL:
        raise ArithmeticError((n, phase, q, winners, expected, max(errors)))
    return max(errors)


def main():
    largest, pairs, last_cross = 0., 0, 15.
    print("    h       G=H    +150=60    -150=60     (degrees)")
    for i in range(1, 21):
        h = i / 2
        q = 2**(-1/h)
        best, cross, reverse = events(q)
        print(f"{h:5.1f} {best:10.6f} {cross:10.6f} {reverse:10.6f}")
        if not (0 < best < cross < last_cross and 0 < reverse < cross):
            raise ArithmeticError(("Event ordering", h))
        last_cross = cross
        phases = {j / 4 for j in range(61)} | {best, cross, reverse}
        for phase in sorted(phases):
            pairs += 1
            for n in (12, 24):
                largest = max(largest, check(n, phase, q))
    print(f"Passed {pairs} distinct (half-life, shift) pairs, "
          f"{pairs * 2 * len(STEPS):,} runs on 12 and 24 sectors.")
    print(f"Largest absolute heat error {largest:.3g}. Tolerance {TOL:g}.")


if __name__ == "__main__":
    main()
