"""SLEEP crossover, independent check of an illustrative two-state model.

Run with Python 3.10+ and NumPy/SciPy installed. Writes sleep_cycles.csv and sleep_horizon.csv
next to this script. All times are dimensionless. No measured inputs.
The matrix calculation tracks physical shapes A, B, so it does not need
the matched/unmatched relabelling used in the analytical solution.
"""

import csv
import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq


@dataclass(frozen=True)
class Rates:
    low: float = 0.01      # loss while matched
    high: float = 0.11     # background loss while mismatched
    k: float = 1.0         # attempt rate while mismatched
    c: float = 0.05        # probability of loss per attempt

    def __post_init__(self):
        if not all(map(math.isfinite, (self.low, self.high, self.k, self.c))):
            raise ValueError("Parameters must be finite.")
        if not (0 <= self.low <= self.high and self.k >= 0 and 0 <= self.c <= 1):
            raise ValueError("Require 0 <= low <= high, k >= 0 and 0 <= c <= 1.")

    @property
    def baseline(self):
        return (self.low + self.high) / 2


def cycle_matrix(h, p):
    """One full period of length 2h. Columns are the two initial shapes."""
    if not math.isfinite(h) or h <= 0:
        raise ValueError("Phase duration must be finite and positive.")
    a, b, r = -p.low, -p.high - p.k, (1 - p.c) * p.k
    phase_a = np.array([[a, r], [0, b]])   # A is favoured
    phase_b = np.array([[b, 0], [r, a]])   # B is favoured
    return expm(h * phase_b) @ expm(h * phase_a)


def long_edge(h, p):
    """Asymptotic log survival ratio per unit time, from the full period."""
    rho = max(abs(np.linalg.eigvals(cycle_matrix(h, p))))
    return math.log(rho) / (2 * h) + p.baseline


def formula(h, p):
    """Closed form for comparison, evaluated over the modest test range."""
    if p.k == 0:
        return 0.0
    s = p.k + (p.high - p.low)
    return math.asinh((1 - p.c) * p.k / s * math.sinh(s * h / 2)) / h - p.k / 2


def finite(n, total, p):
    """Surviving fractions after n whole periods, 50/50 initial mixture."""
    if not isinstance(n, int) or n <= 0:
        raise ValueError("Cycle count must be a positive integer.")
    h = total / (2 * n)
    pop = np.linalg.matrix_power(cycle_matrix(h, p), n) @ np.array([0.5, 0.5])
    responsive = float(np.sum(pop))
    fixed = math.exp(-p.baseline * total)
    return responsive, fixed, math.log(responsive / fixed) / total


def sign(g):
    return "tie" if abs(g) <= 1e-12 else ("responsive" if g > 0 else "fixed")


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def checks(p):
    for bad in (dict(k=-1), dict(c=-0.1), dict(c=1.1), dict(high=0),
                dict(low=-1), dict(low=math.nan), dict(k=math.inf)):
        try:
            replace(p, **bad)
        except ValueError:
            continue
        raise AssertionError(f"Bad parameter accepted: {bad}")

    worst = 0.0
    cases = [p, replace(p, k=0), replace(p, c=0), replace(p, c=1),
             replace(p, high=p.low), replace(p, high=p.low, c=0)]
    for h in np.geomspace(0.1, 12, 81):
        for rates in cases:
            matrix = cycle_matrix(h, rates)
            check(matrix.min() >= -1e-13 and matrix.sum(axis=0).max() <= 1 + 1e-13,
                  "Negative population or spontaneous creation")
            worst = max(worst, abs(long_edge(h, rates) - formula(h, rates)))
        check(abs(long_edge(h, cases[1])) < 1e-12, "No switching should tie")
        check(long_edge(h, cases[2]) > 0, "Costless switching should win here")
        check(abs(long_edge(h, cases[3]) + p.k / 2) < 1e-12, "All attempts fatal")
        check(long_edge(h, cases[4]) < 0, "Equal hazards, costly switching")
        check(abs(long_edge(h, cases[5])) < 1e-12, "Equal hazards, no cost")
    check(worst < 1e-12, "Analytical and numerical edges disagree")
    print(f"486 matrix checks passed. Maximum absolute edge error {worst:.3g}.")


def transient(n, h, p, initial=0.5):
    """Log survival ratio after n whole cycles, independently propagated."""
    seed = np.array([initial, 1 - initial])
    pop = np.linalg.matrix_power(cycle_matrix(h, p), n) @ seed
    return math.log(float(np.sum(pop))) + p.baseline * (2*n*h)


def closed(n, h, p):
    """Log ratio from the exact two-eigenvalue correction, 50/50 start."""
    z = p.k + p.high - p.low
    if not z:
        return 0.0
    x = z*h/2
    y = math.asinh((1-p.c)*p.k/z * math.sinh(x))
    D = (math.cosh(x)/math.cosh(y) - 1)/2
    return 2*n*h*formula(h, p) + math.log1p(-D * math.expm1(-4*n*y))


def horizon(p):
    """Hold timing fixed and compare fresh and periodically settled starts."""
    h = 2.4
    z = p.k + p.high - p.low
    x = z*h/2
    y = math.asinh((1-p.c)*p.k/z * math.sinh(x))
    start = 1/(1+math.exp(x+y))
    cstar = 1-(z/p.k)*math.sinh(p.k*h/2)/math.sinh(x)
    print(f"h = {h}, settled matched fraction {start:.10f}, long-run c* = {cstar:.10%}")
    rows = []
    for n in range(1, 121):
        time = 2*n*h
        fresh = transient(n, h, p)
        steady = transient(n, h, p, start)
        fixed = math.exp(-p.baseline*time)
        check(abs(fresh - closed(n,h,p)) < 1e-11, "Finite formula mismatch")
        check(abs(steady - formula(h,p)*time) < 1e-11, "Settled mix mismatch")
        check(sign(fresh) == ("responsive" if n <= 5 else "fixed"), "Lead reversal mismatch")
        limit = brentq(lambda c: transient(n, h, replace(p,c=c)), 0., 1.)
        if n in (5, 6):
            print(f"Cycle {n} responsive {fixed*math.exp(fresh):.7%}, fixed {fixed:.7%}, c* {limit:.7%}")
        rows.append([n,time,h,fixed*math.exp(fresh),fixed,fresh,fresh/time,
                     fixed*math.exp(steady),limit,cstar])
    with Path(__file__).with_name("sleep_horizon.csv").open(
            "w",encoding="utf-8",newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["cycles","total_time","phase_duration","fresh_responsive",
                         "fixed","fresh_log_ratio","fresh_log_ratio_per_time",
                         "settled_responsive","fresh_loss_ceiling","long_run_loss_ceiling"])
        writer.writerows(rows)
    print("120 matched-duration comparisons and 120 fixed-phase checks passed.")


def main():
    p, total = Rates(), 24.0
    checks(p)
    root = brentq(long_edge, 0.1, 12, args=(p,), xtol=1e-13)
    other = brentq(formula, 0.1, 12, args=(p,), xtol=1e-13)
    check(abs(root - other) < 1e-11, "Crossover mismatch")
    print(f"Long-run break-even phase h = {root:.10f}, period = {2*root:.10f}.")
    print("cycles    h    responsive      fixed     finite edge   long-run edge")
    rows = []
    for n in range(1, 121):
        h = total / (2 * n)
        resp, fixed, edge = finite(n, total, p)
        asym = long_edge(h, p)
        check(abs(asym - formula(h, p)) < 1e-12, "Sweep mismatch")
        check(sign(edge) == ("responsive" if n <= 5 else "fixed"), "Finite sign")
        check(sign(asym) == ("responsive" if n <= 4 else "fixed"), "Long-run sign")
        rows.append([n, total, h, resp, fixed, edge, sign(edge), asym, sign(asym)])
        if n in (1, 4, 5, 6, 120):
            print(f"{n:6d} {h:5.1f} {resp:13.6%} {fixed:11.6%} {edge:+14.9f} {asym:+14.9f}")
    with Path(__file__).with_name("sleep_cycles.csv").open(
            "w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["cycles", "total_time", "phase_duration", "responsive_fraction",
                         "fixed_fraction", "finite_log_edge_per_time", "finite_winner",
                         "long_run_log_edge_per_time", "long_run_winner"])
        writer.writerows(rows)
    horizon(p)


if __name__ == "__main__":
    main()
