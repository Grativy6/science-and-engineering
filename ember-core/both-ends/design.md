# One lane, two starting points

[Viewer](Both-Ends.html) · [Counts](README.md) · [Reports](reports.md)

## What is being timed?

A saved word selects one of 16 original routes and one section of the route. A single 96-bit read retrieves two restart markers. The scanner still checks the original extent and boundary conditions before replay. The changed arithmetic starts at the selected packet. The scanner and recovery never expand two positions together. Every tick in the table is one primary rising edge. A private step is one update of the state inside the reader.

The [clock generator](ends.py) accepts four related 50% duty clocks. Their rising edges occur at 0, ⅛, ¼ and ⅜ of a primary period. Their falling edges fill the second half. An XOR representation of state lets a single next-state function update one bank at a time. If the desired next value is v and the XOR of all other banks is u, storing v XOR u in the active bank makes the combined value equal v. This requires distinct, ordered edges. Reset clears the banks and only the first primary rise can prime them. In the seven-slot control the last falling edge samples an adverse input without advancing arithmetic. The grant and output remain on the primary rising clock.

## Address arithmetic

A packet covers E consecutive addresses. Let x be the zero-based offset. For the eligible families, start at the back when E − 1 − x < x. A tie stays at the front. On each step, an interval of size n that lies wholly before the target in the chosen direction consumes n positions. Within a hit the reverse residual r is translated back to n − 1 − r before owner division. The computed owner, interval order, base and saved word stay in the original coordinate system. Empty candidates have size zero. Reserved addresses still occupy their original space.

The midpoint is an address midpoint. It need not minimize the number of probes. An early simulation found a compact case where simply starting from the back took 720 probes instead of ten. Its address range contained empty candidates. Three additional rules matter.

1. **Crates.** The six ternary axes are in their original order. A missing axis forces digit 0. Decode a counter with only the active axes, inserting zeros in the original places. As the common radix is three, the resulting order is precisely the ordinary order filtered by the forced digits. Count from the last compressed candidate in reverse. Every other predicate still runs in the same lane.
2. **Widths.** For a spare packet taller than 60 rows, count a single width using twelve residue classes. In reverse order, start from the last width and decrement. The final row height at width w is min(h, T − w + 1), so rectangular padding never supplies an owner. At shorter heights keep ordinary forward bisection until at most eight widths remain, then use twelve-step single-width counts. At either end, include the cost of testing the selected width whenever another width still competes. Only the final remaining width is inferred for free.
3. **Other packets.** Aligned groups can be read from either end. Narrow shapes and other groups keep the earlier forward walk. A forward scan and a backward replay are successive parts of one search.

The [independent profile](replays.json) charges every occupied interval. A leaf occupies [a,a+n) inside its packet. Its forward part has length clamp(ceil(E/2) − a, 0, n) when the direction rule applies, and n otherwise. Each nonempty part has constant search cost because its members hit the same candidate from the same direction. Taking the maximum of both costs handles an interval containing the midpoint. There are 6,873 split intervals compact and 13,412 general. The address-weighted mean replay depth over all positions, including holes, moves from 334.05 to 251.66 and from 306.91 to 227.13. These averages assume equally likely positions and do not set release times.

## The one-step crossing

The fixed budget uses the largest scan plus necessary recovery in the **same** section. The old allowances were 1,852 and 1,833. The tight witnesses in the new schedule are both legal.

| Format | Route and section | Saved word | Scan | Replay | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Compact | 4, second | 2,498,222,069 | 1,199 | 480 | 1,679 |
| General | 7, first | 5,529,547,193 | 863 | 786 | 1,649 |

There are five fixed scan and transfer steps, eight for owner selection and latching, and three additional unpacking steps for general. The 33-bit dividend used to consume one leading bit then sixteen pairs. Instead, divide the top three bits by the span first. For spans above seven the leading quotient is zero. Otherwise a three-bit division gives an exact quotient digit and a remainder below the span. Fifteen ordinary two-bit steps finish the division. This saves one step, leaving 1,708 and 1,681 private steps overall.

For W scheduled steps and r arithmetic slots per primary period, the first response is on rise ceil(W/r) + 11. The first rise launches the reader, the next eligible primary rise captures the result, another arms it, and the immediate approved request takes nine more. At seven slots, 244 periods have room for exactly 1,708 steps. The old 1,709-step control needed a 245th work period and replied at tick 256. Cutting the recovery budget one event instead of doing the division faster lost the owner at both tight witnesses. The legal response there is HOLD. No response after a failed recovery is a different outcome.

## Frequency and cost

The [original cell model](../against-the-clock/design.md) is retained. For a pair of edges g periods apart and setup slack s at test period P, the required primary period is P − s/g. All 64 ordered pairs were compared under each load assumption. Both limiting paths run from the Q rise to the T rise, g = ⅛. Compact needs 21.689 ns between these edges. General needs 20.857 ns. Both hold margins are positive after buffering. The supplied nominal constraints include 50 ps of setup and hold uncertainty at one typical corner. No multicycle or false path was added.

First-reply time is (reply tick − 1) times the period. The eight-slot designs must run above 5.626 and 5.691 MHz respectively to improve on the selected two-edge Short Circuit controls. At those break-even periods the separate OpenSTA runs left 530 and 1,108 ps of setup slack. At 6 MHz they missed by 856 and 24 ps. The higher rate also increases the demands on the external clock sources. Mapped state rose from 5,246 to 20,332 flip-flops compact and from 3,970 to 15,210 general. This is separate from the fixed guide budget.

## Unresolved

Only the new eight-work-slot builds were mapped for this comparison. The samples test explicit signals under ordered digital edges. They do not cover arbitrary clock loss, jitter, metastability, physical emissions, actual nonvolatile memory startup, hostile fault combinations or full-chip integration. Physical timing may change the small estimated lead. Nothing in the count proves a global minimum.
