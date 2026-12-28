# On the Wire · PECAN

[**Download the offline viewer**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/on-the-wire/On-the-Wire.html) · [Timing method](method.md) · [Reports and verification](reports.md) · [Map](MAP.md)

**Two edges still win on both readers.** At each layout's own modeled limit, compact answers in 37.517 µs and general in 36.897 µs. That is 1.521 and 1.324 µs ahead of their nearest competitors. Each keeps the original one lane, 16 routes, 192-byte guide and 1,708 or 1,681 private steps.

| Format | Edges | Reply tick | MHz | Before, µs | Routed, µs | Wire, m | Vias |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact | 2 | 865 | 23.030 | 36.057 | 37.517 | 7.062 | 3,067,084 |
| Compact | 4 | 438 | 11.194 | 37.039 | 39.038 | 7.768 | 3,328,067 |
| Compact | 8 | 225 | 5.592 | 38.867 | 40.054 | 9.460 | 4,060,378 |
| General | 2 | 852 | 23.064 | 35.294 | 36.897 | 3.337 | 1,559,061 |
| General | 4 | 432 | 11.205 | 36.106 | 38.467 | 3.804 | 1,743,289 |
| General | 8 | 222 | 5.782 | 36.875 | 38.221 | 4.850 | 2,256,229 |

**General changes places.** Before layout, four phases beat eight. After routing, eight edges finish 0.245 µs ahead of four. At an equal 38.344 µs deadline, the [eight-edge test](reports.md) passed setup by 69 ps while [four phases](reports.md) missed by 71 ps. That reversal is small and specific to these layouts.

**Follow the signal.** In the viewer, select either two-edge design, then Critical nets. The limiting path runs to `match_here`, a private observation point. The two four-phase versions also end there. Keeping that trace local and testing a registered observation point is a natural next experiment. The current run kept its original timing constraints.

## What was verified

- Each complete physical design was placed, legalized, clocked, globally and individually routed, and checked for connectivity. The final layouts have zero detailed-router violations and pass the measured setup brackets, minimum slack, slew and capacitance checks after extraction.
- The initial layouts had no router violations, but four exceeded electrical limits. Stronger drivers and repeated routing resolved the overloaded nets. [The earlier draws](reports.md) remain alongside the accepted results.
- All 357 selected mapped responses matched. The structural check also compared 5,041,612 functional input pins and 453 output bits across the final netlists. Signal sources and inversion parity matched the corresponding pre-placement logic.
- Wire lengths are for routed signals and clocks. Power-grid wiring is separate. Map colors come from cell origins, wire geometry and the limiting timing reports.

Open the downloaded HTML file in a modern browser. To check the results with Python 3.11 or later, extract the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and run the following from this directory.

~~~sh
python3 -B verify.py
~~~

## Unresolved

The geometry is real layout data. The rates are estimates from extracted parasitics, a single non-manufacturable Nangate45 research library and one typical corner. Device measurements, foundry signoff, other placement seeds, actual external clock generation and the energy tradeoff remain open.
