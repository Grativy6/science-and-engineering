# Pocket Guide · three sections in a single walk

[Offline controls](Pocket-Guide.html) · [Source](guide.py) · [Results](results.json) · [Commands](README.md#replay)

## Where the 192 bytes go

The initial fifteen cuts from [Sixteen Doors](../sixteen-doors/limits.py) still select one of sixteen consecutive address ranges. The original four selector bits address a single synchronous 16 × 96 read-only array. There is one read port and no write port. One row arrives on the same rising edge that captures the launch parameters. Its address depends only on the route.

| Field per marker | Bits | Meaning |
| --- | ---: | --- |
| Relative count | 31 | Total address positions from the beginning of this route up to the marker |
| Restart coordinate | 14 | Where the existing generator can continue with empty accumulators |
| Check bits | 3 | Even parity over three disjoint groups of fifteen data bits |
| **Total** | **48** | **6 bytes** |

Two markers per route give 16 × 2 × 6 = **192 bytes**. Counts use 124 bytes across the image, coordinates use 56 bytes, and parity uses 12. [The readable source](image.json) holds the counts and coordinates. [The builder](guide.py) inserts parity and emits the ROM. JSON text size, storage layout rounding, the row register and gate area differ from the logical read-only cost. Both specialized images together take 384 logical bytes.

Marker codes are typed coordinates. The high two bits distinguish mask or full-period spare restart, period, tray family and crate mask. A mask restarts with its original ordering. A spare restart at a width is allowed only at the start of a complete band in the maximal period. A tray coordinate contains the two capacities, a narrow flag and the current width or slope depth. A crate coordinate contains width and mask. No jump is permitted inside a pending veto or a partial sum.

## What runs in hardware

The [walker](walk.inc) enters the original route at its original first state. It visits three consecutive sections, always in order. There are 48 sections in a complete format and exactly sixteen launch choices. For the selected route, the two stored counts and the existing route extent define the three half-open intervals. Relative positions equal to a marker belong to the next section.

1. If an interval excludes the saved position, emit its exact length as a skip on one edge and move to the next coordinate. A skipped packet is marked impossible as an owner.
2. If an interval contains it, run the original scalar arithmetic in that section. The internal decoder finds the owner's packet while the scan continues to the end. The counted length must agree with the guide.
3. End the section on one edge. For a valid word the whole scan therefore spends two skip edges, one section-end edge and the actual work of one section. The scan then waits for the fixed deadline. A clean completion requires one expanded interval, both parity checks, monotone totals and the expected final extent. The original decoder separately requires the matching packet, final cursor, completed scan, stable word and valid owner.

The scan uses a single front, tray and crate sequence and one private phase decoder. The stages share one active cursor. The full 96-bit row is read regardless of which section expands. Relative word position now affects the work *inside* a route. The skip sequence, early matches, private completion and owner signals must stay internal. The recipient sees only the gate's authorized response. The fixed clock is still independent of the private progress signals.

## Why the old addresses survive

For a given route let P(j) be the original number of address positions before a clean restart j. A skipped section [a,b) advances the cursor by exactly P(b) − P(a). An expanded section must cover that same length and use the original order. Induction over the three ordered intervals gives the original cursor at each boundary. The two omitted sections do not contain the requested position. The selected packet and offset are therefore unchanged, provided the guide is correct and the implementation resumes at the right state.

The [joined scan](order.py) exercises all three alternatives separately on each route. It checks both skip extents, then compares every expanded section in turn with the continuous independent No Catalog generator. This includes the original nine rule counts, the individual tray owner positions, reserved intervals, and the prior cycle counts summed over the three expanded portions. An additional [same-route comparison](inside.cpp) uses real legal saved words from each section.

## How to place two markers

[The optimizer](profile.py) records the old clock and cumulative address count at every permitted restart. Use the original order and require a positive address count in each section. For j sections ending at point b, try each legal previous point a. Minimize the larger of the best cost for j−1 sections ending at a and the old edge count between a and b. The base case is zero at the beginning of the route. Every eligible partition has a final boundary, so this recurrence finds the smallest largest section among the given restart points.

| Markers per route | ROM bytes | Compact worst reply | General worst reply | Evidence |
| ---: | ---: | ---: | ---: | --- |
| 1 | 96 | 2,568 | 2,476 | Schedule |
| **2** | **192** | **2,044** | **1,955** | **Compiled circuits** |
| 3 | 288 | 1,777 | 1,746 | Schedule |
| 4 | 384 | 1,585 | 1,591 | Schedule |

For the estimates, add one step per section to the longest arithmetic span, plus fixed costs of 782 compact or 842 general ticks including launch. These figures assume one-cycle reads even for wider rows. The comparison does not exclude different coding schemes, mixed row sizes or new arithmetic.

## Measured deadlines

| Rising edges | Compact | General |
| --- | ---: | ---: |
| Launch with ROM read | 1 | 1 |
| Longest arithmetic span | 1,259 | 1,110 |
| Skips and section end | 3 | 3 |
| Fixed private recovery | 729 | 786 |
| Validation and arming | 43 | 46 |
| **Ready** | **2,035** | **1,946** |
| First approved reply after arming | 9 | 9 |
| **First reply** | **2,044** | **1,955** |

On compact F the marks are at 88,250 and 211,250 within the range. The slow word, 4,201,141,338, is exactly the first address of the middle section. On general 2 the slow word is 2,605,557,136. Both are live. With one less scan tick, shorter examples still arm while both witnesses fail without a strobe. The elapsed counts fit in eleven bits. This design retains the earlier counter implementation.

## Unresolved

The ROM summarizes a fixed version of the grammar. Parity detects a single error in a row. It cannot authenticate a row or rule out coordinated changes. Trusted, correctly provisioned storage remains essential. Abstract operations after mapping the ROM into logic rose from 11,106 to 11,307 and 8,250 to 8,475. Those counts and the raw ROM capacity describe alternative views of the implementation. A placed design would have to establish timing, resource use and leakage independently.
