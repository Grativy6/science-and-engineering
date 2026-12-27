# Skipping impossible families of crates

[Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/skip-ahead/Skip-Ahead.html) · [Results](results.json) · [Original arithmetic](../no-catalog/argument.md)

## What the counter must preserve

The old and new machines must emit exactly the same ordered intervals. Preserving only the number of intervals would allow two saved numbers to trade meanings. The new tail accepts only clock, reset and a run signal from the earlier public scan. The protected word stays with the existing selector. The traversal never changes in response to a match.

A family has a width W between 1 and 6, at least two possible tray capacities from 1 through 7, and an integer phase F. The least stock is B. A capacity k admits relative offsets from 0 to W with offset + F divisible by k. Let aₖ be the smallest such nonnegative offset. A row can select one offset or two consecutive offsets spaced by k. Write lₖ and hₖ for its endpoints. In the original digit order, digit z gives

    lₖ = aₖ + floor(z/2) k
    hₖ = aₖ + ceil(z/2) k.

The combined rows must contain both 0 and W. The highest capacity changes first. A qualifying general-format arrangement has some feasible B for which all counts need the same positive number of two-tray crates. The compact format additionally needs a common billed shipment and must admit no common tray answer at any base. This is the crate branch of the published encoding. Other branches have already handled other cases.

## 1. Remove high digits before counting

Let p and q be the smallest and largest capacities. For a common crate count c the owner base must satisfy

    2k(c−1) + 1 − lₖ ≤ B ≤ 2kc − hₖ

for every active k, with 0 ≤ B ≤ 255 − W. Because zero is one of the offsets and the width is positive, a common crate count requires B ≥ 1. For c = 1, this gives hₖ ≤ 2k − 1.

For c ≥ 2, compare the lower bound from capacity q, where l_q ≤ W, with the upper bound at capacity k. This gives

    hₖ ≤ 2k − 1 + W − 2(q−k)(c−1) ≤ 4k − 2q + W − 1.

Thus a digit whose high endpoint exceeds both ceilings is impossible. The high endpoint never decreases as the digit increases. The counter can shorten the entire digit range to 1 + 2 floor((ceiling − aₖ)/k) choices. A negative gap removes the whole family.

We can sometimes rule out every c ≥ 2 at once. At c = 2, if

    2q + 1 − W > 4p − aₚ,

the base interval is already empty even with the most favorable endpoints. For each subsequent crate the lower requirement grows by 2q and the upper limit by only 2p. In that case, use just the first ceiling. Surviving arrangements necessarily fit one crate at B = 1.

## 2. Reject an impossible suffix

For every unassigned suffix, compute three booleans from right to left. Could it still supply zero, W, or both? A single row can supply both only if both values are available and W = k. Distinct rows can split the work. Union these possibilities with those already available in the shorter suffix. The empty suffix supplies neither. This is an exact induction on the seven capacity positions.

A candidate next digit is viable if the endpoints already covered, the digit and some continuation together cover both extremes. For increasing z, a row can lose zero but never regain it. It can gain W at most once. Consequently the least feasible digit at or above a requested start is either that start or the first digit attaining W. If neither works there is no such continuation.

At startup, fill each position with the least viable digit. To advance, find the rightmost position that can increase while retaining a viable completion. Keep its earlier prefix, make the least feasible increase and fill the remaining positions minimally. Each move is the immediate successor in the original order restricted to feasible endpoints. All intervening rejected prefixes disappear without generating their descendants. No saved list of choices or successor addresses is involved.

## 3. One crate has only three billing bands

When only one crate can be common, the number of trays is one or two. For N peaches, the shipment weighs 150N + 40T + 125 grams and the charge rounds up to kilograms. Under one crate, N is at most 14. Direct substitution gives this partition.

| Peaches | Billed mass |
| --- | --- |
| 1–5 | 1 kg |
| 6–11 | 2 kg |
| 12–14 | 3 kg |

At N = 12 only two trays are possible because no capacity exceeds seven. This detail matters at the second boundary. No band contains two values six apart. A spread of five requires B = 6, so each high endpoint must satisfy hₖ ≤ 2k − 6. For W ≤ 4, B = 1 works. The compact circuit applies these tests while forming the digit ranges.

A common tray answer would also imply a common crate count. If only one crate can be common, the only candidate tray answers are one and two. One is possible if every hₖ < k. Two is possible if max(k + 1 − lₖ) ≤ min(2k − hₖ). These two constant checks complete the compact fast path. The general format needs only the crate test.

When the shortcut cannot prove the case, the circuit intersects the full tray and crate intervals. For each candidate base with a common crate count, it compares bills for the lightest and heaviest possible owners. One more peach outweighs a one-tray difference, so the global extrema suffice. The independent checker instead evaluates the recipe for each endpoint directly. The [test driver](enumerate.cpp) checks both the skipped leaves and actual clocks of surviving ones.

## Example with 12,285 arrangements

Choose W = 6, F = 0 and capacities 1 through 6. The old range sizes multiply to 13 × 7 × 5 × 3 × 3 × 3 = 12,285. At two crates the lower requirement is at least 7 and the upper limit at capacity one is 4. One crate is the only remaining possibility.

The first ceiling leaves 3 choices per capacity, or 729 arrangements. Requiring both extremes leaves 485. In the general format each can use one crate at B = 1. In the compact format the billing proof rules out the whole family. The hardware can apply the latter condition immediately. The player separates the reasons so the counts are understandable.

## One number, two meanings

In IBM’s virtual address layout the two boundaries sit at 2²⁴ bytes and 2³¹ bytes. On MVS/XA the high bit distinguished 24-bit from 31-bit addressing. [IBM’s z/OS concepts, Figure 5 and the surrounding discussion](https://www.ibm.com/docs/en/zosbasics/com.ibm.zos.zconcepts/zconcepts_book.pdf#page=22).

The engineering connection is the interpretation of bits. The PECAN formats store inventory records, and the configured reader supplies their meaning. We deliberately selected two valid synthetic enrollments that share the integer **62,053,906**. The 33-bit version has an extra leading zero. The [test](word.py) enrolled each with the previous compiler and booted the corresponding new hardware.

| Reader | Possible (stock, places per tray) | True stock | First authorized spare answer |
| --- | --- | ---: | ---: |
| 32-bit | (62, 1) or (75, 5) | 62 | 0 |
| 33-bit | (17, 3) or (35, 4) | 17 | 1 |

The same number can be valid under both interpretations. The format and its version must therefore be bound to the reader independently of the number. The example deliberately uses separate trusted trials. It makes no claim about the frequency of such overlaps.

## Cost and limits

The scanner still consumes a fixed number of ticks per format and waits through the last emitted interval. It preserves the earlier interruption and authorization tests. The new prefix and suffix logic is combinational and adds operations. The break-even clock rate is the new tick count divided by the old tick count, times the old clock rate. That is about 30.07% of the old frequency for the lab format and 19.71% for the general format. No clock target has been validated. Neither internal switching activity nor the integrity of physical storage is measured.
