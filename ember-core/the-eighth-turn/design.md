# The Eighth Turn · why 17 shows up twice

[Try it](The-Eighth-Turn.html) · [Circuit](eight.py) · [Measurements](results.json)

A saved number identifies a possible owner inside a group of histories. Getting that owner back is one job. Deciding whether all the histories permit the same answer is another. The experiment keeps both jobs, the earlier vetoes and the original numbering. It changes where the search starts and how many impossible positions it visits.

## The measured clock

| One selected route | Compact | General |
| --- | ---: | ---: |
| 000 · basic, mass, aligned, then minimum capacity 1 with period 2 or 3 | 6,738 | 1,919 |
| 001 · remaining minimum capacity 1 | 6,699 | 6,188 |
| 010 · minimum 2 or minimum 3 through period 60 | 6,304 | 6,304 |
| 011 · remaining spare widths | 6,398 | 6,398 |
| 100 · first tray groups | 5,724 | 5,358 |
| 101 · later trays and smallest crate spreads | 6,121 | 6,489 |
| 110 · middle crate groups | 6,607 | 6,248 |
| 111 · last crate groups | 6,629 | 6,248 |
| Launch + longest active path | 6,739 | 6,490 |
| Fixed private replay | 1,368 | 1,368 |
| Validation and arm | 43 | 46 |
| **Ready** | **8,150** | **7,904** |
| **First approved reply** | **8,159** | **7,913** |

The [walk](walk.sv) latches a three-bit private choice on launch. All rows in the top part of the table are alternatives. Short paths wait for a timer driven by clock, reset and start. A request on the next edge after arming produces its reply nine edges after arming if the release conditions hold. These totals fit a 13-bit time count. The saved identities remain 32 and 33 bits.

The design uses the original specialized front, tray and crate circuits in sequence. They share the phase schedule. Only one is running at a time. A spare replay can borrow the diagonal accumulator when the scan is parked. The four partial sums within that arithmetic and the fixed route comparisons are combinational work within this one-lane design. There are no eight concurrent walkers.

### Why the saved IDs survive

[Enumerate the old intervals](layout.cpp) in order at build time. The entry of each new range is 1 plus the sum of all earlier slot counts times their strides. Seven scalar thresholds per format are compiled into the top. Three are the original boundaries. There is no per-word directory or addressable table in the synthesized design.

| Route | First compact ID | First general ID |
| --- | ---: | ---: |
| 000 | 1 | 1 |
| 001 | 389,148,134 | 608,841,624 |
| 010 | 2,413,681,713 | 3,839,004,021 |
| 011 | 3,300,967,579 | 4,726,289,887 |
| 100 | 3,711,194,685 | 5,136,516,993 |
| 101 | 4,070,481,165 | 6,796,797,723 |
| 110 | 4,128,899,305 | 7,019,986,050 |
| 111 | 4,185,749,563 | 7,154,235,058 |

Compact path 100 stops after tray pair (5,6), general after (5,7). Path 101 takes crates through spread 2 or 3, respectively. Path 110 takes the next widths through (spread 4, mask 121) or (spread 5, mask 119). The scanner encodes mask bits in positions 1 through 7, hence the next masks start at 244 and 240 on its wires.

The first 4,608 and 3,328 addresses in general paths 100 and 101 are reserved. The numerical range includes them. Starting the count at the first valid owner would shift all later words. The [test](streams.py) restarts the circuit eight times as the independent reference stream continues uninterrupted. Matching each interval, owner order and weight preserves the address map by induction. [Separate cold loads](gaps.py) check both prefixes. A correct end count is only one requirement. Removing the last public scan edge [leaves a real match unfinished](early.py), and both readers refuse.

## How the private replay fits

**Narrow trays.** The prior unranker considers subsets of cumulative heights from 1 through W in preorder, with the empty subset first. Positive successive increments must be nonincreasing. If the first height is 1, all later positive increments must equal 1. Only the W initial runs [1], [1,2], …, [1,…,W] survive from that branch of 2^(W−1) possibilities. They already occupy its first W positions. Test the remaining constraints as before.

Keep the empty subset, these W runs and all 2^(W−1)−1 nonempty subsets starting above 1. That leaves W + 2^(W−1) candidates. A compact rank above W skips forward by 2^(W−1)−W before the old unranker runs. No valid shape changes order. At W=6 the old 64 shapes shrink to 38. With the same six offsets on each axis, 38 × 36 = **1,368** private positions instead of 2,304. Individually padding aligned columns to powers of two also lets the generator cap those packets at 1,368 by emitting more of them.

**Spare widths.** Keep the earlier [diagonal sum](../room-to-spare/design.md) and [width bisection](../four-paths/design.md). A large band can still cover 7,424 raw positions. For a starting height above 230, allow at most 16 widths. For 201 through 230, allow at most 32. Apply the old size and compact eligibility limits too. This costs four more groups per reader. A selected word can now find its width before the replay timer runs out.

At every split count the addresses in the lower half. Keep that half for offsets below the count. Otherwise subtract the count and keep the upper half. This also works when the count is zero. [Independent enumeration](widths.py) bounded any branch including its final phase row by 1,365 ticks. A live spare example took 1,363. Starting from widths 65 through 102, the six lower-half sums each cost 195 ticks. Then phase 192 costs 193 ticks, giving 6 × 195 + 193 = 1,363. [The circuit](seams.py) observed those six decisions on both ends of the phase.

The maximum raw group size in the general tray test is 1,554. It includes wide tray bundles whose ordinal is resolved by the existing fixed arithmetic stages. Only packets with a phase replay consume one private tick per candidate. The general aligned example below reaches 1,365. The three remaining edges are margin for that example. The implementation still waits 1,368 on all correctly completed routes.

## Sixteen ticks and a real seventeenth

The [test-only input](sample.py) can reduce the private deadline. It is absent from normal builds. Choose possible capacities 1, 3 and 7. With a phase f, set stock to k − (f mod k) for each capacity k. For f=15 the stocks are (1,3,6). For f=16 they are (1,2,5). All histories require one tray, and the actual owner has capacity 7. The [original enrollment routine](sample.cpp) produces these words.

| Phase | Compact | General | First private match |
| ---: | ---: | ---: | ---: |
| 15 | 100,338,233 | 135,468,034 | 16 |
| 16 | 100,338,988 | 135,468,802 | 17 |

At a cap of 16 the second reader has no recovered owner and stays silent. At 17 both recover, wait for the common schedule and answer one tray with permission. At the ordinary cap of 1,368 both give the same answer. In the deeper general example, ID 165,373,697, tick 1,365 changes silence to a **HOLD** response. The restored owner passes validation. The gate still withholds the tray count.

## A second appearance of 17 · conditional bound only

If we ask for a first reply strictly below 4,096, could we just double the number of paths again? Assume the sum S of today's active route ticks is fixed. Keep the fixed cost F of launch, recovery, validation, arming and reply. Allow any partition of individual scan ticks into R routes at zero extra cost. Then

**Earliest possible worst reply = F + ceil(S / R).**

A smaller largest group cannot hold S ticks in total. Distributing the remainder one tick at a time across otherwise equal groups attains the bound in this relaxed model. Each route can contain at most 4,095 − F active ticks. The [integer check](bounds.py) constructs and checks the split for 1 through 32 routes.

| Format | S | F | Best at 16 | Minimum routes | Best at that minimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Compact | 51,220 | 1,421 | 4,623 | 20 | 3,982 |
| General | 45,152 | 1,424 | 4,246 | 17 | 4,080 |

General divides evenly into 17 groups of 2,656 ticks. That leaves **16 ticks** to the line. At 16 routes the aggregate shortage is 2,416 general scan ticks and 8,436 compact. Keeping 16 routes would require reducing the work, the fixed cost, or both. Real generators cannot restart at arbitrary ticks. A different algorithm can change S or F. This calculation establishes no universal floor.

## Unresolved

The [structural check](cost.py) counts 10,332 and 7,531 abstract whole-reader operations, up from 10,219 and 7,421. These counts do not predict placed area or clock frequency. The selector, path completion, saved words, arithmetic intermediates and owner signals are private. Exposing them would distinguish some histories. [Paired tests](pairs.py) compare the declared digital observations on specific runs. Physical side channels, hostile storage, all possible histories and a global optimality proof remain outside this result.
