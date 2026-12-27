# Sixteen Doors · the cost we changed

[Viewer](Sixteen-Doors.html) · [Circuit builder](doors.py) · [Measured data](results.json) · [Replay](README.md#replay)

The earlier [lower bound](../the-eighth-turn/design.md) assumed fixed total active scan work S and fixed work F after choosing a route, including launch and the approved reply. With sixteen routes, some route needs at least ceil(S/16) active steps. The best imaginable worst reply under those assumptions was 4,623 compact and 4,246 general. Both miss 4,096. The new circuit changes S and F.

| Rising edges | Compact | General |
| --- | ---: | ---: |
| Previous total active work across all routes | 51,220 | 45,152 |
| New total across all routes | 50,269 | 44,249 |
| Longest active route in this build | 3,297 | 3,111 |
| Launch | 1 | 1 |
| Previous private replay | 1,368 | 1,368 |
| New private replay | 729 | 786 |
| Validation and arm | 43 | 46 |
| **Ready** | **4,070** | **3,944** |
| Additional ticks to an approved reply | 9 | 9 |
| **First reply** | **4,079** | **3,953** |

Only the selected route runs. Its unused time is padded. Keeping the old replay with these new scan lengths would give 4,718 and 4,535. The large saving came from recovering the right owner faster. A 12-bit time count suffices for the measured deadlines. IDs remain 32 and 33 bits wide.

## One lane

[The walker](walk.sv) latches one four-bit choice. Its front, tray and crate stages run sequentially. Each edge advances at most one scan state or one recovery step. Fifteen scalar address comparisons are wired into each build. There is no addressable owner table. The scan timer sees only clock, reset and start.

The arithmetic inside a step includes parallel gates. The residue method uses bit masks, population counts and multiplication to produce one subtotal. It has one width cursor, one residue cursor, one accumulated sum and one owner-selection path. There are no parallel width searches or replicated phase engines. Timing and area must account for those extra gates.

## Counting a tall group in twelve steps per width

A spare group represents widths w, left endpoints f and right endpoints f+w. Allowed capacities K divide the period L and are at least the specified minimum. Let h be the number of possible starts at the current width, capped by L and the stock limit. A start needs a multiple of an allowed capacity at each endpoint. For every qualifying f, the address contribution is

~~~text
(256 − w) × sum over k in K of (floor((f+w)/k) + 1 − ceil(f/k)).
~~~

One term counts multiples of k in the inclusive interval. It is floor(w/k) plus one when the distance to the next multiple is at most w mod k. This includes a multiple at the left endpoint.

Write f = r + 12j, where 0 ≤ r < 12. A single tick handles one r. Within that residue, the endpoint tests and the number of multiples are constant for k in {1,2,3,4,6}. For capacity 5 the remainder advances by 2 with j. For capacity 7 it advances by 5. The two patterns therefore repeat after 5 and 7 rows. The tallest column has 22 rows because h ≤ 260. [The arithmetic](stripe.inc) creates the two masks from current operands and ignores rows beyond the height.

Union the left masks and separately union the right masks. Intersect the two unions and the valid-height mask. This permits different capacities to witness the two endpoints. For a compact restricted column with w > 6, the right endpoint must be a multiple of seven unless f = 0. The zero exception marks only row zero of residue zero. Multiply the survivor count by the constant part of the owner count, add the two population counts for the 5 and 7 corrections, then multiply by 256 − w. The twelve disjoint classes cover every start exactly once.

Tall groups use sequential complete widths. Compare the remaining saved offset with a width's total. A smaller offset selects the width. Otherwise subtract the total and advance. The last width needs no total because the packet already matched. For starting height H > 60, cap a group at 1 + floor((729 − H)/12) widths, also retaining the existing start limits. At most twelve times the number of discarded or tested widths plus H ticks suffice. Short groups retain [diagonal bisection](../four-paths/design.md). [Enumeration](widths.py) gives an upper bound of 725 over both methods and the latest live spare match at 723 in each format.

In the two measured long examples, widths 1 through 52 cost 624 ticks. The offset falls inside width 52. Its phase 98 takes another 99 ticks. Compact word 3,344,311,361 has offset 163,812 at that width against a total of 171,360. Compact word 3,344,318,908 has offset 171,359, exactly the final position. The owners have stocks 1 and 252 respectively. The viewer checks all 52 width totals against the measured circuit for both endpoint words in both formats.

## Two other savings

**Opening rules.** Each of three basic rules has one packet with the same extent. Summing 7(w+1)(256−w) for w from 1 through 255 gives 19,801,600. Recover w in the original order, preserving every slot. This takes three scan edges instead of 765. The packet uses the otherwise unused zero minimum of the mass tag. A period must divide the full least common multiple. A proper divisor cannot exceed half of it, so the generator skips the last impossible stretch. Shorter aligned packets add some work back.

**Narrow trays.** Cumulative positive heights follow nonincreasing increments. A shape beginning with 1 must follow a consecutive run. A shape beginning 2,3 can continue only by ones. Beginning 2,5 or higher violates the slope rule. Keep the remaining preorder, including padding where convenient. Reserve six possible x offsets in increasing order and vary the y span according to the first height.

The first implementation mistakenly used the compact offset restriction for long runs beginning with 1 in both formats. General retains extra y values even when compact can omit them. The reference caught a slope mismatch at address 5,137,750,171. [The corrected unranker](narrow.inc) preserves the general slots. Candidate counts by width are 42, 78, 138, 246, 390, 636 for compact and 42, 108, 198, 336, 510, 786 for general. The compact cap of 729 also covers the crate decoder. General word 5,529,547,193 requires tick 786. At 785 it fails closed. At 786 the reader restores the owner and still returns HOLD to the question.

## Restart ledger

Each starting address is one plus the combined extent of all earlier intervals, computed by [the independent original generator](layout.cpp) at build time. The individual route scans below are from [the joined order test](streams.py). When a route begins in a reserved interval the numerical start still includes it.

| Door | Compact first ID | Active ticks | General first ID | Active ticks |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1 | 3,198 | 1 | 3,111 |
| 1 | 195,590,593 | 3,214 | 824,749,030 | 2,893 |
| 2 | 389,148,134 | 3,249 | 2,605,557,136 | 3,110 |
| 3 | 1,003,291,789 | 3,255 | 3,901,685,372 | 2,966 |
| 4 | 2,413,681,713 | 3,172 | 4,642,299,019 | 2,075 |
| 5 | 2,839,560,115 | 3,014 | 4,762,831,844 | 2,961 |
| 6 | 3,300,967,579 | 3,083 | 5,006,719,225 | 2,784 |
| 7 | 3,573,494,187 | 2,999 | 5,136,516,993 | 2,606 |
| 8 | 3,711,194,685 | 2,839 | 6,231,476,411 | 2,753 |
| 9 | 4,009,289,758 | 2,886 | 6,796,797,723 | 2,732 |
| A | 4,070,481,165 | 3,250 | 6,992,656,263 | 2,745 |
| B | 4,122,968,761 | 3,223 | 7,010,180,782 | 2,750 |
| C | 4,129,783,793 | 3,258 | 7,047,667,494 | 2,662 |
| D | 4,150,876,543 | 3,077 | 7,097,186,523 | 2,733 |
| E | 4,186,268,935 | 3,255 | 7,195,027,578 | 2,618 |
| F | 4,201,053,088 | 3,297 | 7,232,196,578 | 2,750 |

The compact bottleneck is door F. The general bottleneck is door 0, one tick ahead in workload of door 2. Removing a single shared scan tick from either design leaves a legitimate path unfinished even with the right final address count. The separate completion guard catches both cases.

## Unresolved

[Structural analysis](cost.py) found 11,106 compact and 8,250 general abstract operations. The predecessor had 10,332 and 7,531. Estimated recovery logic depths rose from 125 to 181 and 61 to 92. Physical frequency and power remain unknown.

[The paired comparison](pairs.py) covers controlled histories and designated public signals. Route, owner, partial sums, memory payloads and match times must remain private. Wider timing observations and physical leakage are open. This establishes a working schedule for these circuits without claiming an optimum.
