# Mirror Harvest · four ways to count less work

[Play the bench](Mirror-Harvest.html) · [Export](harvest.py) · [Test record](results.json)

Chris asked whether the compact PECAN reader can finish before tick 65,536 with one phase lane. The previous [compact build](../the-short-list/design.md) took 132,809. A strict pass needed a saving of at least 67,274. The new clocked build saved **70,515**.

The public counter never sees the saved address. It still evaluates at most one candidate phase on an edge. The seven capacity calculations and the new arithmetic reductions use combinational logic. The private decoder still takes 7,424 edges on every word, including invalid and early matches. No stored address ranges or phase lookup tables are required.

## A clock ledger

| Compact stage | The Short List | Mirror Harvest | Ticks saved |
| --- | ---: | ---: | ---: |
| Launch and three simple rules | 766 | 766 | 0 |
| Masks and common mass | 5,388 | 592 | 4,796 |
| Alignment | 30,631 | 4,561 | 26,070 |
| Spare positions | 20,659 | 20,659 | 0 |
| Wide trays | 8,877 | 8,877 | 0 |
| Narrow trays | 15,522 | 2,179 | 13,343 |
| Crates | 43,499 | 17,193 | 26,306 |
| Private replay, validation and arming | 7,467 | 7,467 | 0 |
| **Ready** | **132,809** | **62,294** | **70,515** |

The public scan ends at 54,827. Approval at the first opportunity yields a public reply at 62,303. The difference between the two readers is now 2,521 ticks, with the compact reader ready first. [Sunflower Step](../sunflower-step/README.md) remains the general reference.

## 1. Jump to a possible common mass

Let p and q be the smallest and largest active capacities. As in [Under a Million](../under-a-million/design.md), t is the tray count for the stock at capacity q. A common mass requires, for each smaller capacity k, an integer d≥0 with

    (q−k)t − q + 1 ≤ (15k+4)d ≤ (q−k)t + k − 1.

At the next unexamined tray count s, let d be the smallest nonnegative integer satisfying the left inequality. A future valid t must use at least this d, since its lower bound can only rise. Therefore

    t ≥ ceil(((15k+4)d − k + 1) / (q−k)).

The compact rule needs at least one positive shift. The first possible positive shift requires (q−k)t ≥ 14k+5, easiest at k=p. Take the maximum of s, that additional bound and all per-row bounds. The real band intersection still runs at the landing. The first band in each mask is tested separately. [Direct inversion](count.py) found all 220 old entries with 464 band tests and 128 mask edges.

## 2. Count a missing prime by a sum

For aligned trays the stock at capacity k is tk−(f mod k). With m owners and original period L, a legal phase consumes m times 256 minus its spread, with that subtraction done first. All-equal stocks or a top above 255 consume no compact positions.

**Regular runs.** Once the two endpoint capacities guarantee the extremes, increasing t preserves that property up to the stock cap. The [earlier full-cycle formula](../under-a-million/design.md) is linear in t. For n complete tray counts starting at t sum the arithmetic progression in one operation,

    m L n [512 − (2t+n−2)(q−p)] / 2.

Round L up to a power of two H and choose n no larger than both floor(7424/H) and floor(255/q)−t+1. The private index yields the tray displacement by shifting and the phase by masking. Padding f≥L contributes zero. This reduces 4,808 full periods to 158 packets.

**Exceptions.** First use [Shorter Shifts](../shorter-shifts/design.md) to remove capacities that cannot change the extremes. Keep all owners and the original order. If the surviving set contains 7, remove it from the public extrema calculation. Otherwise remove 5 if present. Call this prime r. It divides no other available capacity. The reduced period P of the remaining rows is coprime to r.

At one reduced phase the other rows have fixed minimum u and maximum v. Stepping by P cycles through all r residues exactly once. The missing stock therefore takes every value from a=(t−1)r+1 to b=min(tr,255) once, after clipping illegal high values. If v>255 or b<a there is no contribution. Otherwise start with

    (b−a+1)(256−v+u).

Write T(x)=x(x+1)/2 for x>0 and zero otherwise. Subtract T(u−a)−T(u−b−1) for stocks below u. Subtract T(b−v)−T(a−1−v) for stocks above v. If u=v lies in [a,b], subtract an additional 256 for the forbidden tie. Without an independent prime, count the original reduced phase directly. Scale the total by the original owner count and the repetitions of the surviving period in L.

[The circuit](align.inc) took 4,403 exceptional phase edges. The independent count recorded 224 tie corrections in those reduced sums. It matched direct enumeration over 424,719 phases.

**Try the example.** For capacities 2, 3 and 7 at one tray, P=6 and L=42. Phase 4 has stocks 2, 2 and 3. At 4, 10, 16, 22, 28, 34 and 40 the first two stocks stay at two. The third visits each stock from one to seven. There are 4,560 addresses across this row. Phase 40 has three twos. Counting that tie would incorrectly insert 768 addresses. Phase 41 is a second tie with three ones. The last address before these ties is 100,692,653. The next group opens at 100,692,654. Both IDs were loaded through the clocked reader.

## 3. Make the two tray axes share a summary

For a fixed shape width W and capacity range p…q, let d=q−p. The lower and upper sequences come from the same list of nondecreasing concave integer paths. Reversing the capacity index maps an upper correction into a lower correction. Each path A has an allowed range of offsets x as in [Tray Windows](../tray-windows/design.md). Let n(A) be its number of offsets and C(A) the sum of the lower corrections over every offset and capacity, including clipping. The [previous rectangle formula](../the-short-list/design.md) guarantees the slot sums combine without a negative row.

Sweep the path list once for N=Σ n(A) and C=Σ C(A). During a second sweep the whole group of upper paths corresponding to one lower path A has

    N [n(A)(d+1)(W+1) − C(A)] − n(A) C

owner slots. Multiply by 256−W. This is a sum over all upper paths in their existing order, never a swap of two addresses. The [two passes](axes.inc) use 1,089 path visits each plus the earlier transition edge.

**Private order.** Encode the strictly increasing positive cumulative heights as a subset of 1…W. At each partial path, visit its stop first, then each higher continuation in increasing order. Choosing height h leaves 2^(W−h) possible suffixes. The [subset decoder](shape.inc) uses these subtree sizes to recover one candidate path from a rank and rejects increasing slopes. Six more index bits give x and y in the old order. At most 2⁶ × 64 = 4,096 positions fit comfortably within the fixed private pass. [Unpacking](narrow_leaf.inc) checks the original bounds again. The tests count 50,870 entries and all 126 empty rows inside accepted shapes.

## 4. Eliminate impossible invoices before choosing digits

Retain [The Last Crate’s late veto](../the-last-crate/design.md). Incorporate [Sunflower Step’s four dependent bounds](../sunflower-step/design.md) before each public landing. The compact mask exclusions still apply. Every landed candidate receives the full test.

Let aₚ be the first available offset at p and v the last available offset at q. For a common crate count c the base stock B must satisfy

    2(c−1)q + 1 − v ≤ B ≤ 2cp − aₚ.

The difference tightens as c increases. Failure at c=2 certifies at most one crate. For c≥2 the largest feasible high offset at k is bounded by 4k−2q+v−1. This replaces the looser W bound while retaining the one-crate alternative 2k−1.

**Billing bands.** For W≥5 and failure at c=3, only one- and two-crate invoices can help. The one-crate rule requires W=5 and B=6. With two crates each stock uses either three or four trays. The low mass is at most 150B+410 grams and the high mass is at least 150(B+W)+370. A common whole-kilogram bill j requires

    floor((1000j−1410)/150)+1 ≤ B ≤ floor((1000j−370)/150)−W.

Only j=2,3,4 can fit. A one-kilogram bill misses even the lowest high stock. A five-kilogram bill requires B≥24, putting B+W above 28, the maximum two-crate stock. Intersect these bands with the capacity bounds and B+W≤4q. Keep their enclosing interval [l,h] if any survive. Every two-crate witness needs row offsets between 2k+1−h and 4k−l. Include possible one-crate offsets too. Round the new lower edge up to the next allowed residue, preserving the original order.

The [invoice rule](invoice.inc) only removes arrangements with no possible shipping witness. It never treats a tentative bill as a completed decision. The [unpruned oracle](oracle.py) verified every accepted entry against direct physical recipes. The tail visits 9,250 phases and emits 7,652 packets covering all 49,392 logical entries. All four late vetoes remain.

## Unresolved

The compact circuit grew from 8,735 to 10,015 abstract operations. Isolated Yosys path lengths changed from 85/53/149/63 to 75/48/165/118 for the front, trays, crates and private expansion. The shape decoder and invoice comparisons deserve attention during physical mapping. The new reader must retain about 46.9% of the old clock rate to tie its elapsed time. Actual frequency, area and energy remain unmeasured.
