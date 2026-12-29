# One Tile · records

[Design](../README.md) · [Map](../MAP.md) · [Files and measurements](MAP.md) · [Source credits](../NOTICE.md)

## Human notes

28 December 2026 · Christopher D. Pang requested publication. Hearthline Engineering prepared these records from three local SKY130 layouts. The public package supports offline digital simulation and inspection of the saved physical runs. It contains no PDK installation.

## Replay

From the parent directory with Python 3.11 or newer, run the following commands separately.

```sh
python3 -B replay.py
python3 -B replay.py --all
yosys -s compare.ys
```

The first regenerates the viewer in memory, checks layout manifests, checks that the pin stream belongs to the source kit and reads the saved proof and station results. The second repeats those checks and uses Icarus Verilog and vvp to run eight builds in a temporary directory. It checks source or netlist hashes, expectations, lengths and output traces. The third repeats the [fixed 39-step comparison](../compare.sv) and two reachability checks. For a smaller exercise with make and Icarus, use `make -C test test`. It creates simulation.vvp and result.log in test.

Each small design consumed 684 cases. The test checks both bidirectional output buses throughout, 5,856 full status bytes and selected bits on other cycles. All five traces agree across 36,666 samples. The [station](../station.md) uses a separate fixture and three builds. Both sets of gate simulations use functional cell models with no wire delays.

## Area and timing

In the mapped station netlist, 24 escaped signal names now use a relative source name in place of a local build path. The published netlist hash matches that file. All expected response digests remain the original ones. The routed layouts are byte-for-byte unchanged.

The physical flow used Yosys 0.33, OpenROAD 26Q4-4911-gb6acd764df, KLayout 0.30.14 and the [pinned inputs](sources.json). Icarus 12.0 ran the digital tests. A cell footprint is its LEF width times height. Occupancy includes ties, diodes, buffers and taps. Filler is excluded from occupied area and included when cross-checking total row area. The viewer overlays top-level metal from GDS on rectangular cell footprints from placement. It omits via cuts and internal transistor detail.

All three final databases report connected routes and supplies, no final detailed-router or antenna markers and no reported slew or capacitance violations. Reloaded databases and extracted SPEF reproduce setup and hold margins at the typical 25 °C, 1.80 V library. Reports list unannotated drivers including dummy loads and unused tie outputs. No partially annotated drivers were reported. The bus assumes input delays of 0.5 to 4 ns, output delays of −0.1 to 4 ns and 0.25/0.05 ns setup/hold uncertainty.

KLayout assembled cell geometry with the routed DEF using 1 nm database units. We extended routing-purpose metal inside the declared pin rectangles to cover missing portions of 43 contacts already touching the routing. The added area totals 6.45 µm² per layout. Extraction preceded GDS export. Selected [Tiny Tapeout checks](https://github.com/TinyTapeout/tt-support-tools/tree/c32fff6af67e5c959a4ffdd608e95bfa8bf3b199/precheck) covered signal pins, power pins, cell names, boundary and allowed layers. The [export log](streams.txt) records those checks.

## Unresolved

OpenROAD skipped LEF58 enclosure clauses without CUTCLASS. The station models eight control pulses as clocks and assumes a disciplined writer. No end-to-end shuttle build, full rule deck, independent layout-versus-schematic check, multi-corner timing or silicon validation. Static timing cannot establish the truth of externally supplied signer or sensor data.
