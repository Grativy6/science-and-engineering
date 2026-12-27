# Four Paths · how to fit one more timer bit

[Interactive bench](Four-Paths.html) · [Assembly](paths.py) · [Evidence](results.json)

The target was strict. Both simulated readers must arm before edge 16,384 with one phase lane. We also required the first immediately approved answer before that edge. This is a 14-bit **time count**. The 32-bit compact and 33-bit general address formats are unchanged.

## First change · divide by work

[The Fork](../the-fork/design.md) split the inventory range before the first wide tray. The longer side consumed 25,079 or 24,341 edges. A second private direction bit now distinguishes four consecutive regions. There is one selected search per boot, followed by recovery. The [build-time counter](layout.cpp) walks the original generator and emits three scalar thresholds per format. It never emits a table of owners, records or packet offsets. The middle cut is exactly the old boundary. The reader compares the word with fixed format constants.

| Path | Arithmetic in this region | First compact ID | First general ID |
| --- | --- | ---: | ---: |
| 00 | Basic, mass, aligned and spare with minimum capacity one | 1 | 1 |
| 01 | Remaining spare | 2,413,681,713 | 3,839,004,021 |
| 10 | All trays, then small-spread crates | 3,711,194,685 | 5,136,516,993 |
| 11 | Larger-spread crates | 4,128,899,305 | 7,019,986,050 |

Small spreads end at 2 for compact and 3 for general. The compact tray scan takes more ticks so it receives a smaller part of the crate work. The high tray boundary in general starts with the same 4,608 reserved positions as before. Counting from the first legal record instead would corrupt everything after it.

At launch, latch the selected route and its interval endpoints. A group begins at the same address as before because the new cursor starts at one plus the exact extent of every omitted predecessor. The [stream test](streams.py) deliberately changes the route pins after launch, starts each path independently and compares the concatenation with the unbroken original generator. A stable word, one matching packet, the correct final cursor and completed search are all required to commit a result.

## Second change · recover one width by bisection

One old spare packet could reserve 7,424 candidate positions. Shrinking all packets to meet a shorter recovery time would make the first search much longer. Keep those large spare packets. Once the search is parked, reuse the **same four running sums** that counted them. One clock handles one diagonal endpoint. The two jobs never overlap.

Let the candidate widths be [a,b], the saved position within their combined interval be z, and m=floor((a+b)/2). Count the address extent S of the widths [a,m] using the [diagonal formula](../room-to-spare/design.md). The [recovery circuit](seek.inc) then does one of two things.

- If z<S, keep [a,m] with position z.
- If z≥S, keep [m+1,b] with position z−S. An empty lower half always takes this branch.

Since widths were placed in increasing order, the retained interval contains exactly the same address. Each decision strictly reduces the number of widths. At a single width, replay the original phases in order, allowing skipped positions to consume zero addresses. Each partial sum uses the same clipping limits, seven restriction and owner multiplicity as the original full band. The summation registers clear on the last edge of every decision.

### One actual cold load

Compact ID 3,581,492,311 and general ID 5,006,814,619 start at offset 95,394 in corresponding packets. The following steps occurred in both circuits.

| Recovery edge | Widths counted | Addresses | Widths left |
| ---: | --- | ---: | --- |
| 258 | 1–14 | 1,806,485 | 1–14 |
| 516 | 1–7 | 561,694 | 1–7 |
| 774 | 1–4 | 243,269 | 1–4 |
| 1,032 | 1–2 | 95,902 | 1–2 |
| 1,290 | 1 | 36,720 | 2 |

After subtracting 36,720 the residual is 58,674. Phase 256 is the 257th phase examined. The selected owner is therefore known at recovery tick 1,547. The other end of that same phase, 507 addresses farther along, recovers a different owner at the same tick.

The [integer census](proof.py) bounded every possible width path, including the unused tail of the final row, by 1,548 ticks. The latest occupied phase requires 1,547. The [circuit comparison](halve.py) checked all 25,203 internal nodes across both formats against independent width-first sums, including 528 empty lower halves. The [whole-reader test](depth.py) loaded both ends of each of the 223 bands, the two extreme owners above and eight interrupted searches per reader.

## Third change · bound the other groups

The previous narrow layout reserved an eight-by-eight grid per shape. Each axis has only one offset if its initial increment is zero. Otherwise its first offset is positive and its last is at most six. Thus each axis needs at most six choices. Emit a six-by-six grid relative to its two minima and leave out-of-range positions as padding. At most 64 candidate upper shapes times 36 grid positions gives **2,304**. This preserves the old lexicographic order, even when a row or a whole shape is empty.

Limit aligned runs to 2,304 candidates by reducing the columns per packet. Their weight formula and leaf order are unchanged. Compact alignment now needs 4,681 edges, up from 4,561. General needs 270, up from 154. This is a deliberate cost. Earlier wide, mass and crate packets already fit. A fixed 2,304-edge recovery therefore covers all rules. Once an owner matches, the rest of the allotted time is still monitored for stop, loss of binding and changed words.

## Clock ledger

| Active work | Compact | General |
| --- | ---: | ---: |
| 00 · first rules | 13,024 | 7,758 |
| 01 · later spare | 12,018 | 12,018 |
| 10 · trays and small crates | 11,844 | 11,846 |
| 11 · larger crates | 13,235 | 12,495 |
| Launch plus longest route | 13,236 | 12,496 |
| Private recovery | 2,304 | 2,304 |
| Final validation and arming | 43 | 46 |
| **Ready** | **15,583** | **14,846** |
| First authorized reply | 15,592 | 14,855 |

Only the maximum active length enters the public deadline. The [timer](walk.sv) pads shorter routes. With the final search tick removed, the longest route in each build had already found its packet and reached the final cursor but failed its completion guard. The non-overrunning control still armed. This fault experiment does not imply a lower bound on all possible designs.

## What remains private

The protected selector now reveals one of four ranges internally. Variable private width decisions, intermediate sums, packet matches, memory payloads and waiting times can also distinguish owners. For each format we exercised all six pairs of one example owner per path at identical controls. They answered zero spare places, then Hold for capacity. A veto suppressed the next answer. After a committed addition of one peach and a reset the same owners withheld both answers. The public and supervisor signals in the [paired test](pairs.py) matched. Private probes distinguished the paths. These tests cover specific examples and digital signals.

## Unresolved

Using the same Yosys passes, the compact reader grew from 10,064 to 10,219 abstract operations and general from 7,281 to 7,421. The structural check found one front, one crate engine and no addressable lookup memory or latches. Neither this nor the clock count determines mapped frequency, area, energy or analog leakage. The shortest provable deadline for the full architecture remains open.
