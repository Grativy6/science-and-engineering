# Room to Spare · why the sums preserve the address

[Play the experiment](Room-to-Spare.html) · [Build notes](README.md) · [Evidence](results.json)

PECAN restores the owner’s history from an integer. Its position in an ordered sequence of intervals matters. The public scanner sees clock, reset and start. Only the private selector knows which interval is wanted. We can add interval lengths in any order inside a consecutive group provided the selector can still reproduce the old order, including holes. [The mirror test](../shorter-shifts/walk.md) shows what goes wrong if the second condition is dropped.

Here one lane means one candidate phase or one family step per clock. The endpoint counter handles a single right endpoint. The private decoder visits one original candidate per edge. Fixed arithmetic on the seven capacities, a few running sums, and a four-term inclusion–exclusion formula cost combinational logic. No second phase scanner or address catalog is present.

## 1. Count spare positions along a diagonal

Keep the old capacity minimum m, period L, spread w and phase f. Let K contain the divisors of L from m through 7. Let M be the least common multiple of m through 7. Define

    T = 254 + m − (L if L differs from M, otherwise 0)
    g = f + w

Then the original domain is 0 ≤ f < L, 1 ≤ w ≤ 255, g ≤ T. Each endpoint must be divisible by at least one member of K. For a fixed k, owner offsets correspond to multiples of k in [f,g]. Counting zero as a multiple, the number strictly before x is ⌈x/k⌉ for nonnegative integral x. Put

    C(x) = sum over k in K of ⌈x/k⌉.

An accepted pair has C(g+1)−C(f) slots, each occupying 256−w positions. In the player’s period-six example, at g=6 the four starts 0,2,3,4 have 9,6,5,4 slots. Their combined weight is

    9×250 + 6×252 + 5×253 + 4×254 = 6,043.

The old order visits w first and f second. Take a band of adjacent widths [a,b]. Visit g from a through min(T,b+L−1). For each g, the eligible starts are the divisible values in [g−b,g−a] intersected with [0,L). This moving interval admits at most one new start g−a and loses at most one g−b−1 per edge. Keep four integer totals over those starts,

    N = number of starts      F = sum of f
    P = sum of C(f)           Q = sum of f C(f).

Expanding (256−g+f)(C(g+1)−C(f)) and summing gives the entire diagonal in one expression,

    (256−g)(N C(g+1) − P) + F C(g+1) − Q.

If g misses every capacity the weight is zero. The running totals must still advance. When g exceeds 256, signed intermediate arithmetic matters.

The compact seven rule survives. When m=1, 7 divides L and L differs from 420, split the band after width six. For w>6 and g not divisible by seven, only f=0 is permitted, exactly when g≤b. Its contribution is (256−g) C(g+1). [The circuit](head.sv) implements the split. [The verifier](budget.py) separately counts actual multiples in width-first order.

## 2. Choose the replay cost

A band beginning at a needs at most min(L,T+1−a) phase rows. Round this height up to a power of two H. With a fixed private replay budget R take as many full columns as fit,

    b = min(255, T, a + floor(R/H) − 1)

subject to the compact split. Save a, b, log₂ H, L, T and the eligible capacities in the internal descriptor. For zero-based private index i recover f from its low bits and w from the high bits. Reject padding beyond L or T before assigning it weight. Thus the first admissible member is the first old leaf, the next is the next old leaf, and so on. Every record gets exactly R recovery edges, even if it was in a different section or its match was early.

The search checked **every integer R from 729 through 8,191**. The lower end can hold the full six-digit ternary group below. The upper end fits the existing 13-bit inspection count. The objective was public endpoint edges plus R. The remaining work is independent of R. Both formats reached a minimum at **7,424**. Public endpoint work was 19,735 compact and 19,233 general, plus the unchanged 924 period transitions in each. The deepest occupied position was 7,420, counting from one.

This minimum is scoped to greedy, power-of-two-height rectangles, the given split and the stated range. It does not bound other group shapes or circuits. The player recomputes all 7,463 cases per format. Only the selected setting with all optimizations was built and clocked.

For a width up to 255, one phase has at most the sum of ⌈256/k⌉ over k=1…7 slots, which is less than 670. Even 7,424 × 670 × 256 fits a signed 32-bit packet weight. For intermediate terms, f≤259 in the feasible triangle, N≤260 and C(g+1)<700. The four running sums and their products in the displayed expression remain within signed 32-bit range. The cumulative address cursor retains its 33 bits.

## 3. Compact wide trays move in parallel lines

Use the [Tray Windows bounds](../tray-windows/design.md). At a fixed shape and x,y, the low stock anchor is X=(t−1)p+1+x and the high anchor is Y=tq−y. For each capacity k the original absolute limits are

    max(X, (t−1)k+1+U(k)),    min(Y, tk−V(k)).

The corrections U,V are fixed and nonnegative. As soon as t−1≥x and t≥y, every k>p clears the lower clip and every k<q clears the upper clip. At k=p or k=q the corresponding pair of lines has identical slope. All later limits therefore move by k per step in t. Relative to X both move by k−p. The row lengths and number S of owners stay constant. A row fits in k positions, so its length minus one fits in three bits. The first relative lower endpoint needs eight bits.

Over n remaining tray counts, with initial spread W and d=q−p, add the decreasing strides by arithmetic progression,

    S n [2(256−W) − (n−1)d] / 2.

Multiply before halving. The [packing rule](wide.inc) grouped 78,856 original tray entries in 2,083 runs. The [decoder](recover.sv) restores the t-dependent endpoints and stride for each member. Short initial runs and narrow shapes use the earlier arithmetic.

## 4. General one-crate families

Keep the [Skip Ahead one-crate certificate](../skip-ahead/design.md). It ensures the general rule accepts every surviving arrangement covering both extremes. A capacity has one digit or three. With two possible stock values they mean low only, both, or high only, contributing one, two, or one owner slots. Capacity seven has one choice because the spread is at most six.

Count the weighted product four ways. Start unrestricted, subtract products that forbid the low or the high extreme, then add back the product forbidding both. A forbidden extreme can remove a fixed row entirely or force the opposite singleton. Start each term with one arrangement and one owner per capacity. Each free ternary row triples the arrangements and triples the current slot sum plus one additional slot per old arrangement. A forced singleton changes neither total. Multiply the signed combination by 256−w for the packet weight.

[The family arithmetic](family.inc) emits this result on the preparation edge. It removes 239,531 individual tests across 11,412 groups. During private replay, six base-three digits enumerate at most 729 positions, highest capacity changing first. Require zero in all inactive and fixed positions. Reject missing extremes. The surviving subsequence has the old mixed-radix order. Families outside the certificate use the original solver. The compact reader keeps [The Last Crate’s late veto](../the-last-crate/design.md) throughout.

## 5. What the clock measured

| Work | Compact | General |
| --- | ---: | ---: |
| Launch, basic rules, mass and alignment | 36,785 | 6,274 |
| Spare bands and period transitions | 20,659 | 20,157 |
| Wide and narrow trays | 75,269 | 20,008 |
| Crates | 132,292 | 92,778 |
| **End of public scan** | **265,005** | **139,217** |
| Private replay | 7,424 | 7,424 |
| Validation and arming | 43 | 46 |
| **Ready** | **272,472** | **146,687** |
| Earliest approved reply | 272,481 | 146,696 |

The intermediate estimate with only the spare change was 349,245 and 386,218. The compact tray saving is 78,856−2,083 = 76,773. General saves 239,531 crate edges. The measured whole readers agree with both differences.

## Unresolved

The new public scan still spends 132,292 compact ticks and 92,778 general ticks on crates. Further reductions could target empty phase preparation, provided they preserve the ordering and the late veto. Yosys counts 7,438 and 6,618 abstract operations. To beat the previous elapsed startup time, compact would need to retain over 58.24% of its former clock frequency and general over 29.57%. No physical timing, power or storage behavior was measured.
