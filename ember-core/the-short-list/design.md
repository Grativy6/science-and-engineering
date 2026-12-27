# The Short List · 132,809 compact ticks

[Interactive bench](The-Short-List.html) · [Assemble the RTL](assemble_list.py) · [Evidence](results.json) · [Nametags](receipts.md)

We needed to save 122,473 ticks from [Room to Spare](../room-to-spare/design.md). The new compact circuit saves 139,663. It still accepts one phase at a time and visits one candidate per private replay edge. It retains the earlier packing and the 7,424-tick deadline on every word. The seven capacity bounds and a fixed number of arithmetic sums are combinational work.

## 1. Count a whole rectangle of narrow trays

Take the [previous narrow limits](../tray-windows/design.md#narrow-windows). A shape fixes the spread W, capacities p through q, corrections U(k), V(k) and two independent inclusive ranges x₀…x₁ and y₀…y₁. A row at k has endpoints

    lower = max(U(k), [x > q−k])
    upper = W − max(V(k), [y > k−p]).

Here brackets denote zero or one. Let A and B be the two range lengths. The uncut row has r = W+1−U−V slots. At a zero U correction, let X be the number of x exceeding q−k. Otherwise set X=0. Define Y analogously for V and k−p. Summing over the rectangle gives

    A B r − B X − A Y.

The row cannot be over-subtracted. U+V is convex in k and at each endpoint is at most W, so r≥1. Subtracting on both axes requires U=V=0 and therefore r=W+1≥2. The sum even permits a row to disappear. Multiply by 256−W to get address length.

[The packing logic](narrow.inc) uses the family edge already spent computing the bounds. It removes 50,870 output edges. The [decoder](unpack.inc) reads one pair per private edge from an eight-by-eight grid with x in the upper three bits. It skips padding and restores individual bounds and slots in the old order.

## 2. Jump over phases that cannot supply the endpoints

For a current phase f and capacity k, the next strictly positive step to a possible low endpoint is dₖ=k−(f mod k). The corresponding step for a high endpoint is eₖ=k−((f+W) mod k). Every surviving future phase must allow both endpoints somewhere. It must also have at least one usable offset at every k. While moving toward the next multiple at k the first offset cannot fit within W before step dₖ−W. Take

    jump = max(minₖ dₖ, minₖ eₖ, maxₖ(dₖ−W)).

This is a lower bound. Landing on an impossible phase causes another check. No phase before that landing can work.

When 2q+1−W>4p the [one-crate certificate](../skip-ahead/design.md) applies to every phase for that mask. At W=6 one crate cannot give a common bill. At W=5 a common bill would need base six, impossible at minimum capacity below three. These masks skip 13,043 phases. The arithmetic jump skips 23,876 more. We visit 17,723 of 54,642. Move to the next mask as soon as the next phase reaches the limit, saving 720 end checks.

## 3. Count one-crate arrangements by the stock levels where they change

Under the single-crate certificate, the old ceilings already enforce that an invoice can agree. The remaining exclusion is a common tray count. The general [three-choice formula](../room-to-spare/design.md#4-general-one-crate-families) gives a weighted total covering both extremes before that exclusion. Subtract only the exceptional arrangements described below. The uncertified cases retain [The Last Crate](../the-last-crate/design.md) checks.

Write aₖ=(−f) mod k for the first offset. A fixed row has offset aₖ. A free row has choices low only, both, or high only, with high aₖ+k. A two-offset row can never give a single tray count because its endpoints are exactly one capacity apart. Every excluded arrangement therefore has one slot per active capacity.

**One tray.** All rows must use the low choice. This gives exactly one excluded arrangement if a fixed row supplies W. The family feasibility check already ensures zero is possible.

**Two trays.** Put uₖ=k−aₖ. At positive base stock b, a low singleton needs two trays when uₖ < b ≤ k+uₖ. A high singleton needs two when b ≤ uₖ. Each row’s choice is therefore forced once b is known.

1. The lower bound on b is one plus the larger of the greatest fixed uₖ (zero for none) and the smallest k whose first offset is zero. These force all fixed rows to fit and a low zero to survive.
2. The upper bound is at most minₖ(k+uₖ) and 255−W. If no fixed row supplies W, also cap it by the greatest uₖ of a free row whose high choice supplies W. If a fixed row already supplies W, cap it by the largest free uₖ. This last restriction excludes the all-low vector already counted under one tray. An empty maximum here is zero.
3. Within the remaining inclusive interval [L,H], a row changes from high to low only on crossing its uₖ. If L≤H there are 1 plus the number of distinct free thresholds with L≤uₖ<H. Otherwise there are none. Simultaneous changes count once and no row ever switches back.

[The arithmetic](jump.inc) forms a seven-position indicator for those distinct thresholds directly from the active rows. It is temporary logic. No stored answer table is read. Subtract the number of excluded arrangements times the number of active capacities from the weighted total.

The [independent digit check](thresholds.py) counted 51,154 candidate arrangements, 4,482 exclusions and 46,672 retained leaves. The public counter emits those leaves as 5,669 nonempty groups on their phase preparation edges. During private replay the decoder tests each member directly for both common tray counts, independently of the threshold shortcut.

## Clock ledger

| Stage | Before | After | Saved |
| --- | ---: | ---: | ---: |
| Launch through wide trays | 66,321 | 66,321 | 0 |
| Narrow trays | 66,392 | 15,522 | 50,870 |
| Crates | 132,292 | 43,499 | 88,793 |
| Recovery, validation, arming | 7,467 | 7,467 | 0 |
| **Compact ready** | **272,472** | **132,809** | **139,663** |

The crate saving is 51,154 individual tests, 13,043 mask skips, 23,876 phase skips and 720 removed transitions. The first prediction of 133,529 still included those transitions. The compact scanner ends at tick 125,342. With stable storage, neutral controls and immediate approval, the first public answer arrives at 132,818. The unmodified general control arms at 146,687 and replies at 146,696.

## Unresolved

Compact reachable abstract operations increase from 7,438 to 8,735. The four isolated longest paths in public front, tray, crate and private expansion logic change from 85/47/150/62 to 85/53/149/63. A path operation can be a multiplier or a small gate. The new reader needs more than 48.74% of its predecessor’s clock frequency to improve elapsed startup time. No physical clock or chip area has been established.
