# Shorter Shifts · how one calculation counts two phases

[Play the bench](Shorter-Shifts.html) · [The eight-paper walk](walk.md) · [Circuit](fold.sv) · [Evidence](results.json)

The reader wakes with a saved integer. Imagine the integer as a seat number in a very long theater. The public counter needs to find how many seats each section occupies. The private decoder needs the right person in the right seat. Counting two mirror sections together is fine. Exchanging their seats changes the answers.

The scanner never sees the saved integer. The existing private selector observes the stream, records the matching packet and relative position, and expands that packet in its original order. This experiment changes the weights and grouping strategy in the opening scan. It retains the earlier mass rule, tray and crate searches, 420-tick private expansion, final arithmetic, and the permission checks.

## 1. Which capacities can affect the count?

In an aligned group with t trays, capacity k and phase f, the stock is

    y(k,f) = tk − (f mod k).

Let p and q be the smallest and largest capacities. The stock of a capacity lies in [tk−k+1, tk]. An interior k can never change either extreme if

    t(k−p) ≥ k−1      and      t(q−k) ≥ q−1.

The first inequality puts even its lowest value at or above the highest possible p value. The second puts its highest at or below the lowest q value. Ties are safe. Dropping k here affects only the arithmetic for the spread. Its owners still count and every original row reappears during replay.

Let L be the original least common multiple, and R the least common multiple of the surviving capacities. Every extreme now repeats with period R dividing L. In compact format each phase contributes the original number of owners times 256 minus the spread, interpreted as

    members × (256 − max y + min y)

when min y < max y ≤ 255, and zero otherwise. Both the legality test and the length repeat. Sum one reduced cycle and multiply by L/R. The circuit computes the quotient by restoring only the missing prime powers of 2, 3, 5 and 7. No variable divisor or stored period list is needed.

For all seven capacities with t=5, only 1, 6 and 7 need take part in the extreme test. A 42-phase sum counts all 420. With t=37, only 1 and 7 survive. The high end can exceed 255, so the circuit tests all seven residues and repeats that sum sixty times. No valid phases get rounded up into the clipped end.

If only p and q survive, t(q−p) > q−1 guarantees positive spread, and tq ≤ 255 guarantees a legal top. The [old full-period sum](../under-a-million/design.md) then works even for some t below q. The new condition admits 4,808 of the 5,260 groups. Of the remainder, 189 have shorter periods. The general reader continues reserving every aligned position, including holes that fail validation.

## 2. The mirror

For a spare-place window fix width w, minimum capacity m and period L. Eligible capacities are the divisors k of L with m ≤ k ≤ 7. The original window starts at zero. Its exclusive end H is the smaller of L and 255−w+m, with L subtracted from the second bound when L differs from the full period of m through 7. An empty window advances once and contributes zero.

In phase f the owner slots for capacity k are the integers i in [0,w] satisfying k | (f+i). An entry needs both extremes to occur, possibly at different capacities. Each slot occupies 256−w positions. Consider

    g = (−w−f) mod L       and       i′ = w−i.

Because k divides L, g+i′ ≡ −(f+i) modulo k. Every owner slot has exactly one reflected partner, and the two endpoint conditions exchange roles. Applying the reflection twice returns the original phase. It preserves the weight before any additional pruning. It need not preserve the meanings of the slots.

For m ≥ 2 the circuit evaluates only the smaller representative of a pair and only when an eligible k divides that start. To see why clipping works, if a retained f has a smaller partner, that partner is nonnegative and smaller than H, hence retained too. When f is the representative, it contributes once for itself and a second time precisely when f < g < H. A fixed point and a partner outside the window both cost one copy.

Let b = (−w) mod L. The possible representatives form at most two intervals,

    [0, floor(b/2)]      and      [b+1, floor((b+L)/2)],

intersected with [0,H). This follows by writing g as b−f or b+L−f. The next possible start strictly after x is the minimum of x + k − (x mod k) over the eligible k. Jump to the next interval when needed. The right endpoint still gets checked. The circuit tracks b by decrementing it with wrap as w advances. In a two-lane tick the second start depends on the first jump. That saves ticks and adds a real combinational path.

| Case | m, L, w, H | f → g | What counts |
| --- | --- | --- | --- |
| Pair | 2, 4, 2, 4 | 0 → 2 | Three slots twice |
| Fixed point | 2, 4, 4, 4 | 0 → 0 | Five slots once |
| Clipped | 2, 6, 248, 3 | 0 → 4 | 250 slots once |
| Broken symmetry | 1, 14, 8, 14 | 13 → 7 | Compact keeps 13 and excludes 7 |

The [finite check](count.py) found 30,888 live pairs, 3,201 live fixed points and 44,829 live singletons after clipping, shared by both formats in the m ≥ 2 branch. Together they account for 109,806 live phases there.

## 3. The unit capacity and its exception

With m=1, capacity one always realizes both ends. For each k write H=ak+b and w=ck+d with ordinary remainders. Each f gives c slots, plus one if (−f mod k) ≤ d. A full period has d+1 bonuses. The short tail includes residue zero once if b>0, and its remaining bonuses come from residues at least k−d. The sum for k is

    Hc + a(d+1) + [b>0] + max(0,b+d−k).

Summing this over eligible k costs one width tick. This also explains why using the average of a full cycle for a short tail would be wrong.

The [existing compact corpus restriction](../no-catalog/corpus.hpp) is specific to the lab. When m=1, w>6, 7 divides L and L differs from 420, only f=0 and positive f with 7 dividing w+f remain. The first positive start is 7−(w mod 7), then step by seven. At w=8, L=14, the permitted values are 0, 6 and 13. Reflection sends 13 to 7, so even a complete period can have an unpaired live phase. The explicit progression handles this branch without mirroring it. Use general format for an unqualified corpus.

## 4. Count together, read in order

A subtotal register accumulates the weight until the group ends. The emitted descriptor always carries the full original phase span. An empty group occupies zero positions. Every omitted position in the compact format still gets zero length during expansion, while a reserved general position consumes its original length. The selector can therefore subtract whole packets without seeing any left-out intermediate phases. The existing [private expansion](../under-a-million/phase.sv) recovers the particular leaf and the residual address in increasing phase order.

Bounds are small. In one spare window H ≤ 255−w+m. Since w ≥ 1 and m ≤ 6, there are at most 260 starts. Each start has at most 7 × 256 slots. Even 260 × 7 × 256 × 256 fits a positive signed 32-bit subtotal or weight. Alignment needs at most 420 × 7 × 256 per group. The cross-group cursor retains the earlier 33 bits. No packet length, match location, grant, or reply is loaded from a catalog.

## 5. Clock ledger

| Rising edges after reset | Compact ×1 | Compact ×2 | General ×1 | General ×2 |
| --- | ---: | ---: | ---: | ---: |
| Start and simple | 766 | 766 | 766 | 766 |
| Masks and mass | 5,388 | 5,388 | 248 | 248 |
| Aligned | 30,631 | 17,752 | 5,260 | 5,260 |
| Spare, including period scan | 146,256 | 77,536 | 136,986 | 73,378 |
| Tray | 152,042 | 152,042 | 20,008 | 20,008 |
| Crate | 242,199 | 242,199 | 332,309 | 332,309 |
| Recovery and arming | 463 | 463 | 466 | 466 |
| **Ready** | 577,745 | **496,146** | **496,043** | 432,435 |
| First authorized reply | 577,754 | 496,155 | 496,052 | 432,444 |

A lane evaluates one candidate phase per edge. Complete residue sums have their own combinational logic. The answer to the same-width design question is two lanes. If each build gets its own width, the general one gets by with one. Compact at one is a measured miss for this design. There is no lower bound here on every possible circuit.

## Unresolved

Yosys reports 7,477 abstract operations for compact ×2 and 6,062 for general ×1 versus 8,215 and 7,262 for the earlier ×8 builds. The front-only longest operation paths change from 89 to 146 and 88 to 76. A modulo operation and a simple gate each count as one operation in this comparison. These are structural clues. Mapping, frequency, area and energy remain open. To match the earlier eight-lane elapsed boot time the two target readers would need roughly 1.032 and 1.168 times its respective clock frequency. The next practical question is how much of the compact path can be computed before the current phase arrives.
