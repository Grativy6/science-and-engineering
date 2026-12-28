# From ticks to elapsed time

[Viewer](Against-the-Clock.html) · [Results](README.md) · [Timing evidence](reports.md)

## What we timed

The four original [Quarter Turn](../quarter-turn/quarter.py) reader exports retain the same one phase lane, sixteen starts, 192-byte guide image and permission semantics. One specialized design takes two edges per primary period. The other also accepts Q, a same-frequency clock a quarter period behind I. Its four state banks alternate in the order I↑, Q↑, I↓, Q↓. Only I↑ releases an answer. The quarter-period relationship must survive any physical implementation.

We used Yosys and Berkeley ABC to translate each complete design into cells from the same [Nangate45 library](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/20253ba8421cf2d9e57001da128d8b7e37b40468/flow/platforms/nangate45/config.mk). [OpenSTA](https://github.com/The-OpenROAD-Project/OpenSTA) calculated timing from the gate netlist, Liberty delay tables and declared clocks. The [platform description](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/master/flow/platforms/nangate45/README.md) identifies this as a non-manufacturable research library. These results cannot set the frequency of an FPGA or a fabrication process.

### Operating assumptions

- One typical process corner, 1.10 V and 25 °C, ideal 50% duty clocks with 20 ps clock transition and 50 ps setup and hold uncertainty. The uncertainty is a chosen sensitivity case. No clock tree is placed. The final SDC is in each run's margin.tcl.
- Data inputs reference the rising edge of I. Assumed external input delays are 100 ps minimum and 200 ps maximum with 30 ps transition. Output delays are 0 ps minimum and 200 ps maximum with 5 fF load on every output, including debug pins. Reset is released for timing analysis. Internal asynchronous control checks remain enabled.
- The main comparison uses the library's 5K_hvratio_1_1 fanout model. It is a statistical wiring assumption. The pin-only comparison removes the default wire-load declaration from a temporary Liberty copy and leaves the cell equations and output loads intact. No parasitics were extracted from a layout.
- The ROM specification was preserved. Gate mapping implements it with logic. No extra macro access or storage wake delay is added. The startup and grant protocol is the one in the clocked tests.
- No path was marked false or multicycle. There are two constant endpoint warnings per build. The unconnected timing destinations are the fixed zero section[3] and the 1 tied to the priming register data input. [Retention checks](retain.py) verify those constants. We make no claim about asynchronous off-board inputs, analog reset release or metastability.

## The calculation

For an edge pair let g be the fraction of the primary period between launch and next eligible capture. It is one for a same-edge path, one half for opposite edges of I, and one quarter for adjacent events with quadrature. The timing run reports setup slack s at a known primary period T. With the reference delays and constraints fixed, the effective required time is gT − s. The minimum period allowed by the pair is therefore T − s/g. Use the largest value over *all* ordered pairs. This is a model limit with zero setup margin left under the chosen assumptions.

At a period P in nanoseconds the primary rate in MHz is 1,000/P. If the first reply arrives on rising tick N, the time from the first rising edge is (N − 1)P/1,000 microseconds. Tick counts come from the original compiled runs and were checked again by replaying the mapped gates.

| Format and clock | Limiting edges | Effective time per limiting path | Primary period | Primary rate | Time to reply |
| --- | --- | ---: | ---: | ---: | ---: |
| Compact · two | I↑ → I↓ | 41.113 ns | 82.227 ns | 12.16 MHz | 78.20 µs |
| Compact · four | I↓ → Q↓ | 41.066 ns | 164.263 ns | 6.09 MHz | 79.01 µs |
| General · two | I↑ → I↓ | 40.243 ns | 80.487 ns | 12.42 MHz | 75.90 µs |
| General · four | I↓ → Q↓ | 40.662 ns | 162.650 ns | 6.15 MHz | 77.58 µs |

A roughly 41 ns calculation takes half a primary period in one design and a quarter in the other. Both compact schedules still perform 1,882 private steps and both general schedules perform 1,866. The four-phase schedule uses fewer primary periods, but the primary period grows accordingly. For the same workloads, four phases would need a little over 50.58% of the two-edge clock frequency to tie. The main estimates reach about 50.06% compact and 49.49% general.

The compact two-edge path runs from the decoder's selected packet into the next quotient. The other three headline limits run from a crate phase register to the mask update. These are structural paths. Static timing can include transitions that never appear in an actual request. Several edge pairs are close. Shortening one reported path alone may uncover another immediately.

### Independent checks and sensitivity

Global setup checks at 1% longer periods passed. At 1% shorter periods each one failed. The independent slack predictions and timing reports agree within 3 ps. The final minimum-delay margins with the chosen 50 ps allowance were about 35 ps compact and 41 ps general. The pinned evidence shows the complete measured brackets and the path endpoints.

| Alternative assumption | Compact · two | Compact · four | General · two | General · four |
| --- | ---: | ---: | ---: | ---: |
| Pin loads only · MHz | 13.05 | 6.52 | 13.10 | 6.51 |
| Pin loads only · first reply | 72.87 µs | 73.83 µs | 71.96 µs | 73.30 µs |
| Test clocks · 10 MHz two, 5 MHz four | 95.10 µs | 96.20 µs | 94.30 µs | 95.40 µs |

Only the first two rows change the load model. The wiring sensitivity is larger than the difference between architectures. These alternatives do not constitute statistical error bars or frequency guarantees.

## The short path that needed more time

Every initial mapping failed the library transition limit on some outputs. One control signal drove 99 sinks in each general build. Distribution trees reduce the load at each driver. After that change, the short asynchronous reset-release path into the armed flag still failed its removal check. We inserted six non-inverting delay buffers on that branch. At 50 ps of assumed uncertainty, the common gate release still failed by about 24 ps. Six further buffers before its distribution tree closed the modeled check. This also delays assertion, a hardware tradeoff that needs independent review. No reset or stop function was disabled.

| Model | Original maximum-transition pin violations | Added buffers in final mapping | Final mapped cells |
| --- | ---: | ---: | ---: |
| Compact · two | 178 | 53 | 592,295 |
| Compact · four | 222 | 61 | 634,610 |
| General · two | 142 | 45 | 301,630 |
| General · four | 142 | 45 | 332,688 |

These are counts for the mapped netlists, distinct from the abstract operation counts in prior labs. Buffering belongs to this study's implementation flow. No change was made to the published reader RTL. The extra buffers preserve Boolean connectivity. Zero-delay replay checks the functional result, while separate timing reports assess the modeled propagation and timing constraints.

## Unresolved

The next physical comparison needs a chosen target, placement, clock distribution, extracted interconnect, corner and variation analysis, asynchronous release checks, and measurements on a device. A real placement could reverse this small lead. Frequencies here cover PECAN only, with none of Ember's inference, external storage latency or physical clock startup included.
