# Count the cycle once

[Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/under-a-million/Under-a-Million.html) · [Measured results](results.json) · [Previous scanner](../tray-windows/design.md)

## Contract

A saved number selects one position in a sequence of arithmetic descriptions. A faster scanner must preserve the complete sequence, including holes in the general format. It cannot use the private number to decide which public scan work to perform. The position, owner values, lookup timing and candidate replies are private. Only the existing permission gate can release an answer.

The old opening scan consumed 927,494 ticks before the two tray searches and the crate logic. [The replacement](prefix.sv) keeps the simple rules, then groups the mass, alignment and spare-place entries. It emits a packet describing consecutive old phases and the total number of addresses they occupy. Empty compact phases consume no addresses. The scanner needs no stored list of phases, lengths, answers or offsets.

## 1. Common weight without a search through all 256 stocks

Fix a capacity mask with at least two tray sizes. Let p and q be its smallest and largest capacities, m the number of active capacities, and y the stock at capacity q. For positive y let t = ⌈y/q⌉. Another capacity k has stock n and tray count T. For a common tray-inclusive mass,

    150y + 40t = 150n + 40T
    15(y − n) = 4(T − t).

Since k ≤ q, n cannot exceed y at equal mass. Thus n = y − 4d and T = t + 15d for some nonnegative integer d. To fit that tray count, y must lie in

    (t−1)k + 1 + (15k+4)d  ≤  y  ≤  tk + (15k+4)d.

Intersect this interval with (t−1)q + 1 through min(255,tq). For an intersection, (15k+4)d must be between (q−k)t−q+1 and (q−k)t+k−1. The difference between these bounds is q+k−2 ≤ 12, strictly smaller than 15k+4. At most one multiple fits. Use the greatest multiple no larger than the upper bound, then intersect all candidate intervals to check feasibility.

Within the resulting band the values of d are fixed, so the stock spread is 4 max(d). Every y in the band consumes exactly m × (256 − 4 max(d)) addresses. An empty band or zero spread contributes nothing to the compact format. Zero stock at q would also imply zero spread. The ascending t intervals partition y in the original order.

The compact circuit checks 5,260 bands and emits 152 nonempty groups covering the original 220 entries. The general format counts all 256 candidate stocks at once for each mask, even where no working owner can be restored. The private decoder rechecks legality.

## 2. All aligned phases in one calculation

For t trays and phase f, the count at k is nₖ = tk − (f mod k). Let L be the least common multiple of the capacities. In the regular region t ≥ q and tq ≤ 255, the smallest count occurs at p and the largest at q. For successive capacities the leading increase is t and the maximum residue is q−1. This also guarantees a positive spread and legal stocks.

Each residue 0 through k−1 occurs L/k times in a complete cycle. Put d = q−p. The compact position stride at f is 256 − td + (f mod q) − (f mod p). Summing over phases and owners gives the exact integer length

    m × L × (512 − 2td + d) / 2.

The hardware multiplies before dividing by two. For t=10 and capacities 1 through 7, the 420 phases cover **585,060** compact addresses. The general format reserves m × L × 256 = **752,640**. The narrow leading counts and partial final counts outside the regular region are checked explicitly for the compact build. The general build always knows the reserved length, so it counts every aligned cycle as a group. All nine earlier rule types remain available.

## 3. Spare-place phases and one or eight lanes

The existing spare rule supplies a stock spread W, minimum capacity and period. For an eligible k and phase f, let u = (−f) modulo k. The possible relative counts are u, u+k, … through W. Writing W as a quotient and remainder shows that the slot count is

    floor(W/k) + 1 if u ≤ W mod k
    floor(W/k)     otherwise.

A phase still needs at least one capacity realizing each extreme. The compact format retains its previous divisibility restriction. For every admitted phase the position stride is 256−W. The new design sums the slot counts of adjacent phases and multiplies by the stride. The eight-lane build performs up to eight such checks together, masking any lanes beyond the last phase. These lanes also handle compact alignment exceptions. They do not multiply the number of complete readers.

## 4. Recovery without a table

The selector counts packet lengths in the old order. If the protected number is in a packet, the selector saves its relative offset. After the public scan, [phase recovery](phase.sv) walks the packet in phase order. Subtract the length of each valid entry strictly before the target. A compact phase that was eliminated takes zero addresses. A reserved general-format hole retains its addresses but fails validation. Once an entry matches, the residual number is precisely the offset within the old entry. The unmodified divider, tray expansion and owner checks can continue.

All cases spend exactly 420 recovery ticks, even when the match is early, the packet is short or the selected entry was an ordinary tray or crate. 420 covers the largest common period of capacities 1 through 7 and every mass or partial packet. The owner word, binding and stop inputs remain monitored throughout recovery. A test changed the word at replay index 418 and restored it at 419. The fault survived until the regular validation deadline.

This ordering argument depends on exact group lengths and faithful scalar reconstruction. [The private test port](inspect.sv) expands packets with the scanner clock held. [The verifier](check.cpp) compares every logical entry to the earlier independent generator. It also checks that the sum of expanded entry lengths equals each emitted packet’s weight, so grouping cannot silently slide the following address.

## Tick budget

| Scheduled work | 32 · one | 32 · eight | 33 · one | 33 · eight |
| --- | ---: | ---: | ---: | ---: |
| Start and simple rules | 766 | 766 | 766 | 766 |
| Capacity masks and mass | 5,388 | 5,388 | 248 | 248 |
| Alignment | 79,858 | 14,318 | 5,260 | 5,260 |
| Spare phases | 471,161 | 65,536 | 471,161 | 65,536 |
| Tray search | 152,042 | 152,042 | 20,008 | 20,008 |
| Crates | 242,199 | 242,199 | 332,309 | 332,309 |
| Private phase recovery | 420 | 420 | 420 | 420 |
| Earlier final checks and arming | 43 | 43 | 46 | 46 |
| **Ready** | **951,877** | **480,712** | **830,218** | **424,593** |

The previous scanner’s tray and crate tick counts are unchanged. After arming, immediate request and approval still require nine edges before the public strobe. Final withdrawal wins.

## Cost and limits

Both lane counts are separate builds for each width. There is no lookup memory in the checked RTL. Combinational arithmetic, temporary working registers, the original retained word and the independent owner and history logic are real costs. Yosys counts abstract operations. It does not establish mapped chip size or maximum frequency. To beat one lane in elapsed time, the eight-lane build needs roughly 50.5% of the one-lane clock frequency in the lab format, or 51.1% in the general format.

The timings assume immediately available, stable, protected inventory memory and neutral controls. A delayed binding or held control can delay or prevent arming. Public schedule independence does not prove immunity to analog leakage, internal bus observations or storage faults. A changed recipe, capacity range or record version requires new arithmetic and compatibility checks.

## Unresolved

A useful physical comparison would synthesize both lane counts for one target and measure the longest combinational path, frequency and energy. Today’s result concerns modeled rising edges.
