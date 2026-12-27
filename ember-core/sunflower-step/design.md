# How far can a single phase lane jump?

[Player](Sunflower-Step.html) · Math Workshop’s jump · [Implementation](leap.inc) · [Checks](results.json)

## 1. Apply the workshop result literally

A phase f describes an interval [f,f+w]. For this interval to survive, each end must be divisible by some active capacity, and the interval must contain a multiple of every active capacity. Fix the next unexamined start s. Let gₖ be the distance to the first multiple of k at or after s. Use a nonnegative remainder, gₖ = (−s) mod k.

The first possible start must wait at least min gₖ. The far end must wait at least min ((gₖ−w) mod k). For the interval to reach every required multiple, it must also wait at least max gₖ − w. All three conditions are necessary together. Therefore the public lower bound is

    D(s) = max(min gₖ, min ((gₖ−w) mod k), max(0, max gₖ−w)).

Move directly to s+D(s), clamped to the exclusive limit. A jump can land on an impossible phase, so recheck the full predicate. If it succeeds, finish that phase’s work before using s=f+1. No protected word, match, ordinal or permission enters this arithmetic.

The circuit computes the gaps as (k−(s mod k)) mod k and (k−((s+w) mod k)) mod k. The third term subtracts only after checking gₖ>w. This avoids both negative remainder conventions and unsigned underflow.

**Measurement.** The workshop-only build keeps the previous end transitions. Its 28,652 in-limit checks replace 54,642. The scan therefore saves 25,990 edges with no extra jump edge. All 13,710 live phases remained in order. A live phase has viable endpoint digits. Later crate tests can still reject every leaf, which happened in 27 phases.

## 2. Which capacities could actually supply the far end?

The [existing upper ceilings](../skip-ahead/design.md) allow a high endpoint no greater than max(2k−1, 4k−2q+w−1), where q is the largest active capacity. To reach w we need at least one of

    2k > w        or        2k > q.

Keep every capacity in the start and interior tests. Use only this smaller set for the far-end minimum. It always includes q. The new restriction follows from the old ceiling and is safe even where the single-crate rule is stricter.

At the landing we can also certify more whole families. Starting from the first offset aₖ < k, a row with at most three digits can reach at most aₖ+k ≤ 2k−1. When this holds for every row, base stock one puts all owners into a single crate. The general format needs no common-bill or tray exclusion. We can count this whole family with the [existing three-choice sum](../room-to-spare/design.md#4-general-one-crate-families).

This applies to 2,217 additional phases and 15,758 additional arrangements. The scanner counts 255,289 accepted entries in 13,629 groups on their preparation edges. Of the 1,904 remaining candidate arrangements, 871 survive. The total stays 256,160. The compact reader still needs [its late veto](../the-last-crate/design.md) and did not change.

For individual candidates, test the first crate count on the first available edge. At c crates the feasible base interval is the intersection of

    2(c−1)k+1−lₖ ≤ B ≤ 2ck−hₖ.

If the next lower bound at q already exceeds the next upper bound at the smallest capacity p, stop. Those bounds move apart because q>p. This takes 2,207 individual edges. The [new tail](tail.inc) also leaves a mask as soon as its next landing reaches the limit, removing the earlier extra end transition.

## 3. Taking several bounds before one test

A monotone lower bound can be applied to its own landing. If f is live and x≤f, then x+D(x)≤f. By induction, every finite composition stays at or before f. The four-pass circuit wires four instances in series. It has one phase cursor, one full phase test, one digit stream and one private recovery lane. The additional lower-bound arithmetic has real cost. The one-pass builds give a comparison without the extra copies.

With capacities 1, 5 and 7 and width one, the four live starts are 0, 14, 20 and 34. After finishing phase 0, the next unexamined start is 1. Four successive bounds give 6, 9, 13 and 14. The four-pass design pays one landing edge at 14. The original proposal checks 6, 9 and 13 as well. In both designs the original entries at 14 retain their ordinals.

| General schedule | Setup and end edges | PREP visits | Remaining individual work | Crate total |
| --- | ---: | ---: | ---: | ---: |
| Prior | 1,488 | 54,642 | 36,648 | 92,778 |
| Workshop jump | 1,488 | 28,652 | 36,648 | 66,788 |
| Tighter bound | 768 | 21,789 | 2,207 | 24,764 |
| Four passes | 768 | 14,701 | 2,207 | 17,676 |

All three new schedules left 53,909 other edges unchanged. They arm at 120,697, 78,673 and 71,585 respectively.

## 4. A separate packing change

[Room to Spare](../room-to-spare/design.md) padded each spare column to a power of two. The [exact build](exact.py) saves the actual maximum column height H instead. For the band starting at spread a, H=min(L,T+1−a). Fit floor(7424/H) columns before clipping at the final spread. Decode private index i by column floor(i/H) and row i mod H. The original phase and clipping checks still exclude any unused short tails. This reduces the spare work from 19,233 to 17,569 endpoint edges. The 924 period transitions are unchanged.

In the general format every aligned tray count for a fixed mask reserves L phases of equal size, including holes. We can therefore group consecutive tray counts too. Each full column is L high. A packet of n columns has n × L × members × 256 positions. The decoder restores the original tray count and phase by division and remainder and keeps the old validity flag. This changes 5,260 groups into 154 without altering the 424,719 logical entries.

The two changes save 1,664 + 5,106 = **6,770** more edges. The final public scan takes 57,345. Add 7,424 private edges and 46 validation and arming edges to get **64,815**. With immediate approval the first reply comes at 64,824. Both counts fit in a 16-bit unsigned timer. The inventory word still needs 33 bits in this format.

## 5. Is there a floor?

For this particular tightened successor, a fixed point satisfies D(f)=0. No composition can skip one because each jump stays at or before every later position meeting the same necessary bounds. In this domain there are 13,772 fixed points. Of them, 62 fail the final phase predicate. The [finite sweep](sweep.py) first visits just those fixed points at depth 42.

Hold every other part of exact packing fixed. The estimate then bottoms out at **50,114 + 13,772 = 63,886 ticks**. This is 929 fewer than the fastest measured build. The 42-pass depth is an arithmetic experiment. A different bound or representation can change the floor.

## Unresolved

Four-pass and exact packing both have 7,086 abstract operations in this Yosys comparison. The latter contains four additional divides and four additional multiplies, and other counts fall. Exact packing must retain more than about 90.54% of the four-pass clock frequency to win in elapsed time. The next useful test is to map these circuits to the same target and compare the actual longest path.
