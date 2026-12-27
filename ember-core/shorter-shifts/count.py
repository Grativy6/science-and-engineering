"""Count cold edges and check the two changes of variables against scalar definitions."""
import json
from collections import Counter
from math import lcm
import sys


def check(truth, where):
    if not truth:
        raise ArithmeticError(where)


def divup(x, y):
    return (x+y-1)//y


def align():
    old, new, stats = Counter(), Counter(), Counter()
    for mask in range(1, 128):
        ks = [k for k in range(1, 8) if mask & (1 << (k-1))]
        if len(ks) < 2:
            continue
        p, q, L = ks[0], ks[-1], lcm(*ks)
        for t in range(1, divup(255, q)+1):
            active = [k for k in ks if k in (p, q) or (k-p)*t < k-1 or (q-k)*t < q-1]
            R = lcm(*active)
            fast = len(active) == 2 and (q-p)*t > q-1 and t*q <= 255
            def row(cover, f):
                a = [t*k-f%k for k in cover]
                return min(a), max(a)
            def length(pair):
                lo, hi = pair
                return len(ks)*(256-hi+lo) if lo < hi <= 255 else 0
            direct = [row(ks, f) for f in range(L)]
            folded = [row(active, f) for f in range(R)]
            check(direct == folded*(L//R), (ks, t, active))
            weight = sum(map(length, direct))
            if fast:
                check(2*weight == len(ks)*L*(512-(2*t-1)*(q-p)), (ks, t))
            stats["groups"] += 1
            stats["direct_phases"] += L
            stats["shorter_period"] += (R < L and not fast)
            stats["closed_groups"] += fast
            stats["positions"] += weight
            for n in range(1, 9):
                old[n] += 1 if q <= t and t*q <= 255 else divup(L, n)
                new[n] += 1 if fast else divup(R, n)
    check((stats["groups"], stats["direct_phases"]) == (5260, 424719), "alignment domain")
    return old, new, stats


def unrestricted(ks, w, H):
    total = 0
    for k in ks:
        a, b = divmod(H, k)
        c, d = divmod(w, k)
        total += H*c + a*(1+d) + int(b > 0) + max(0, b+d-k)
    return total


def spare():
    old, new = Counter(), {32: Counter(), 33: Counter()}
    stats, examples = Counter(), {}
    for m in range(1, 7):
        high = lcm(*range(m, 8))
        stats["period_ticks"] += 1
        for L in range(2*m, high+1, m):
            stats["period_ticks"] += 1
            ks = [k for k in range(m, 8) if L % k == 0]
            if lcm(*ks) != L:
                continue
            stats["periods"] += 1
            for w in range(1, 256):
                H = min(L, 255+m-w-(L if L != high else 0))
                stats["width_visits"] += 1
                # Literal count of qualifying owners by their position in the width.
                slots = Counter()
                for k in ks:
                    residues = Counter((-i) % k for i in range(w+1))
                    for f in range(max(H, 0)):
                        slots[f] += residues[f % k]
                direct = []
                for f in range(H):
                    both = any(f % k == 0 for k in ks) and any((f+w) % k == 0 for k in ks)
                    direct.append(slots[f] if both else 0)
                stats["phases"] += len(direct)
                for n in range(1, 9):
                    old[n] += max(1, divup(H, n))
                trials = 1
                weight = 0
                if H > 0 and m == 1:
                    weight = unrestricted(ks, w, H)
                    stats["dense"] += 1
                elif H > 0:
                    hits = Counter()
                    trials = 0
                    for f in range(H):
                        twin = (-w-f) % L
                        if twin < f or all(f % k for k in ks):
                            continue
                        trials += 1
                        pair = (f, twin) if f < twin < H else (f,)
                        value = direct[f]
                        for y in pair:
                            check(direct[y] == value, (m, L, w, f, y))
                            hits[y] += 1
                        weight += len(pair)*value
                        if value:
                            case = "outside" if twin >= H else "fixed" if f == twin else "two"
                            stats[case] += 1
                            if case not in examples:
                                examples[case] = [m, L, w, H, f, twin, value]
                    check(all(hits[f] == 1 for f in range(H) if direct[f]), "coverage")
                check(weight == sum(direct), (m, L, w, H, weight))
                for bits in (32, 33):
                    trim = bits == 32 and m == 1 and w > 6 and L % 7 == 0 and L != 420
                    count, total = trials, weight
                    if trim and H > 0:
                        keep = [0, *range(7-w%7, H, 7)]
                        count = len(keep)
                        total = sum(slots[f] for f in keep)
                        for f in keep:
                            g = (-w-f) % L
                            if g < H and g not in keep:
                                examples.setdefault("trim", [m, L, w, H, f, g, direct[f]])
                    oracle = [v for f, v in enumerate(direct) if not (trim and f and (f+w) % 7)]
                    check(total == sum(oracle), (bits, m, L, w))
                    stats[f"kept_{bits}"] += sum(v > 0 for v in oracle)
                    stats[f"positions_{bits}"] += (256-w)*total
                    for n in range(1, 9):
                        new[bits][n] += max(1, divup(count, n))
                if H <= 0:
                    break
    check((stats["period_ticks"], stats["periods"], stats["phases"], stats["kept_32"], stats["kept_33"])
          == (924, 60, 470183, 191545, 247204), "spare domain")
    check(set(examples) == {"trim", "two", "outside", "fixed"}, "witnesses")
    return old, new, stats, examples


def study():
    old_a, new_a, a = align()
    old_s, new_s, s, examples = spare()
    table = []
    for bits in (32, 33):
        fixed = 766 + (5388+152042+242199+463 if bits == 32 else 248+20008+332309+466)
        for n in range(1, 9):
            aa, ab = (old_a[n], new_a[n]) if bits == 32 else (5260, 5260)
            sa, sb = old_s[n]+s["period_ticks"], new_s[bits][n]+s["period_ticks"]
            table.append(dict(bits=bits, lanes=n, fixed=fixed, old_align=aa, align=ab, old_spare=sa,
                              spare=sb, before=fixed+aa+sa, ready=fixed+ab+sb, reply=fixed+ab+sb+9))
    check([r["before"] for r in table if r["lanes"] in (1, 8)] == [951877,480712,830218,424593],
          "previous clocks")
    print("PASS", a, s, examples)
    print("Before and after", [(r["before"], r["ready"]) for r in table])
    return dict(table=table, align=a, spare=s, examples=examples)


if __name__ == "__main__":
    result = study()
    if len(sys.argv) == 2:
        with open(sys.argv[1], "x", encoding="utf8") as out:
            json.dump(result, out, indent=1)
