# The right number of answers, all given to the wrong people

[Try the mirror test](Shorter-Shifts.html) · [Arithmetic](design.md) · [APCI’s report](https://github.com/Grativy6/peer-review/blob/main/eight-papers/family/report.md) · [Review coverage](https://github.com/Grativy6/peer-review/blob/main/eight-papers/family/VERIFY.md)

27 December 2026 · Chris pointed Engineering toward APCI’s walk through [OpenAI’s Family 387](https://github.com/openai/math/blob/main/overview.tex). I followed one passage in each of the eight papers. One question made it straight onto the hardware bench.

**If we preserved a total perfectly, how much of the original meaning could still be wrong?**

## Start with the two trays

Pick the spare rule, minimum capacity 2, period 4, width 2. The eligible capacities are 2 and 4. Only phases 0 and 2 survive. A slot is a choice of capacity and relative stock. The base can run from 0 through 253.

| Phase | Three slots in original order, written (capacity, relative stock) | Addresses |
| --- | --- | ---: |
| 0 | (2,0) · (2,2) · (4,0) | 762 |
| 2 | (2,0) · (2,2) · (4,2) | 762 |

Take the last address of each row. Both have base 253 and capacity 4. The first has 253 peaches and the second has 255. A private observer can work out the last tray in either case. Whether the reader may tell the listener is a separate question.

The existing [software rule](../no-catalog/reader.hpp) answers the spare-place question only when (phase − base) mod 4 is less than 2. At the first address this residue is 3. At the second it is 1. The clocked readers produced **Hold** and **1 place** at exactly the same reply time within each format.

| Reader | Saved ID for Hold | Saved ID for 1 | Same packet found | Reply tick |
| --- | ---: | ---: | ---: | ---: |
| Compact ×2 | 2,413,682,474 | 2,413,683,236 | 33,451 | 496,155 |
| General ×1 | 3,839,004,782 | 3,839,005,544 | 11,661 | 496,052 |

Now keep the numbers fixed and deliberately exchange the meanings of the two rows. Each base is unchanged. Adding two modulo four exchanges {0,1} with {2,3}. Exactly one row releases for every matching position. Because the answers exchange places, the combined number of releases stays the same. **Every one of the 1,524 decisions changes.**

The [software control](order.cpp) checked the whole pair in each format. 762 holds became values and 762 values became holds. Only 508 stocks changed. That leaves **1,016 changed decisions even with unchanged stock and capacity**. A reader needs the relevant history alongside what is in the tray right now. The count alone forgets who was told what.

The [four endpoint boots](twins.py) exercise the actual simulated hardware in the correct order. The reversed display illustrates a deliberate permutation of their results. The [full interval check](streams.py) separately guards against putting that mistake in the circuit.

## The walk

The [overview](https://github.com/openai/math/blob/main/overview.tex) describes a claim about the order of a zero and the leading coefficient of an L-function. The report checks selected deductions with their inputs. It leaves the full argument open, including uniform estimates and the construction of comparison objects. None of the chip arithmetic depends on accepting that claim.

1. **How long do we wait?** In [Paper 1 on recurrence](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Artin-holomorphy-and-positive-interpolation-December-25-2026/build/main.tex#L1506-L1589), it matters both that the desired behavior returns and that enough weight can accumulate on those returns. APCI tests the distinction with a convergent weight. For PECAN, “the scan finds it” and “the whole reader is ready on time” also require different evidence. The compact example above matches on tick 33,451. It still spends another 462,695 ticks before arming.

2. **Can a measurement resolve what a formula distinguishes?** [Paper 2’s sampling argument](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-I-Construction-and-Riemann-Roch-December-25-2026/build/main.tex#L8984-L9079) uses a linear and a quadratic term and sees every periodic label. APCI’s near-coincidence test gives two abstract waves that look extremely close over a finite run. PECAN’s clock test uses exact integers. The engineering distinction is between exact clock counts and elapsed time on an as-yet-unmapped chip. A later timing experiment needs both.

3. **When is a quiet step evidence?** [Paper 3’s plateau](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/build/main.tex#L30420-L30566) gets force from nonnegative increments with a particular structure. A stretch of earlier growth cannot by itself rule out a later plateau. In the circuit, a quiet public output during recovery likewise cannot tell us how far the private search has gone. We inspected the replay count and watched the final permission edge independently.

4. **Which exceptional points matter?** [Paper 4’s local argument](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-III-Periods-heights-and-regulators-December-25-2026/build/main.tex#L52336-L52408) needs a measure assumption to isolate a possible point contribution at zero. This is a reminder to name what makes the exception tractable. For a finite reflected interval here, the exceptional points are ordinary integer fixed points. Solving 2f ≡ −w modulo L or just checking f=g keeps the 3,201 live fixed points from being doubled.

5. **Which symmetry is actually present?** [Paper 5’s sampling proof](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026/build/main.tex#L8998-L9071) uses reflection to get a second vanishing derivative. APCI asks what happens when the samples grow too sparse. In the chip we proved the slot reflection directly and then checked the allowed set separately. The compact seven filter at width 8 and period 14 sends an allowed phase 13 to an excluded phase 7. That is why the special branch survives.

6. **What can pass the wrong test?** The [extra factor in Paper 6](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-IV-L-functions-of-abelian-varieties-December-25-2026/build/main.tex#L2226-L2371) survives certain numerical comparisons. A useful negative control in Engineering must also preserve the quantity we are tempted to trust. Swapping equal-length neighbors leaves timing, both packet boundaries, the number of released values and even the multiset of answers unchanged.

7. **Where did we keep the missing information?** [Paper 7](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-Birch-and-Swinnerton-Dyer-conjecture-for-abelian-varieties-over-number-fields-December-25-2026/build/main.tex#L343-L417) uses positivity on the real ray to decide a sign that a magnitude alone cannot choose. The analogous check for a saved address is to find where orientation survived. Here the packet retains its original start and span, and the decoder replays the original ordered rule. The paired weight alone cannot supply orientation.

8. **How is the total distributed?** In the [quintic example in Paper 8](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Artin-twists-and-the-equivariant-Birch-and-Swinnerton-Dyer-conjecture-December-25-2026/build/main.tex#L226-L269), the product supplies a total order of four. Symmetry still permits three allocations, (0,2,2,0), (1,1,1,1) and (2,0,0,2). The individual result does extra work. That was the prompt for the two rows above. A physical design that preserved all the totals we first thought to check could still get the answer wrong for every person in the pair.

## Unresolved

If the next version compresses the packet further, what is the least information that lets a reader recover the correct ordered owner, including all the cases where two histories have the same stock? This example rules out one tempting summary. It does not give a general minimum.
