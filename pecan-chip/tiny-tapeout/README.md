# One Tile

[Download the offline viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/tiny-tapeout/One-Tile.html) · [Source and test kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/tiny-tapeout/PECAN-Tile-Source.zip) · [Pin guide](docs/info.md) · [Map](MAP.md) · [Evidence](records/README.md)

## Human notes

28 December 2026 · Christopher D. Pang requested the Tiny Tapeout feasibility study and its publication. Hearthline Engineering prepared the layouts, fixtures and offline replay using the SKY130 digital template.

## What fits

**A 1×1 project carries the two-slot grant exercise, both receipt slots, the complete 128-bit comparison, one A-to-successor handoff and the byte interface.** Its 178 flip-flops and supporting cells use 48.03% of the placement rows. The old controller alone mapped to 714.44 µm². Keeping enough evidence for two separate lamps costs much more.

| Layout | Mapped logic µm² | Placed µm² excluding filler | Row usage | Flip-flops | Routed wire | Setup / hold slack |
|---|---:|---:|---:|---:|---:|---:|
| [1×1 rotating](layouts/1x1/tt_um_pecan.gds) | 6,987.95 | 7,921.35 | 48.03% | 178 | 13.911 mm | +7.971 / +0.181 ns |
| [1×2 buffered](layouts/1x2/tt_um_pecan.gds) | 13,098.81 | 14,535.19 | 42.43% | 303 | 28.319 mm | +7.931 / +0.181 ns |
| [3×2 station](layouts/3x2/tt_um_pecan_station.gds) | 43,482.95 | 54,857.61 | 49.48% | 972 | 213.276 mm | +84.918 / +0.195 ns |

The first two use a 20 ns clock. The [station](station.md) uses a 100 ns test bus with eight individually modeled 200 ns pulse clocks. Compare slack within the same schedule. These are successful footprints. The minimum possible footprints and maximum operating frequencies remain open.

Using the [Tiny Tapeout SKY130 dimensions](https://github.com/TinyTapeout/tt-support-tools/blob/c32fff6af67e5c959a4ffdd608e95bfa8bf3b199/tech/sky130A/tile_sizes.yaml) and [template](https://github.com/TinyTapeout/ttsky-verilog-template/blob/9b7c4c5441c83268b3e53596b471a4e92a3e2ab5/src/config.json), the 161 × 111.52 µm outline has 338 sites in each of 39 rows, or 16,493.32 µm² after margins. The 60% placement target leaves about **1,975 µm²** above this design for an initial estimate. Extra wires and buffers compete for that space. The gold tick in the viewer marks that planning target.

## Why one copy works

The unwrapped [Same Socket reader](../resident-interlock/socketlab.sv) has 279 input bits. The [project pins](https://github.com/TinyTapeout/ttsky-verilog-template/blob/9b7c4c5441c83268b3e53596b471a4e92a3e2ab5/src/project.v) give us eight control inputs, eight more used as data, and eight outputs, plus clock, enable and reset. The other output paths in the floorplan drive the direction and values of bidirectional pads. Here they are tied low.

Both versions receive 16 data bytes per 128-bit word. The buffered version keeps a challenge and a whole return. The rotating version keeps the challenge, compares the incoming byte to its front, remembers any mismatch and puts the original byte at the back. After 16 comparisons the challenge is in its original order for the other lamp. Frame length, the nonzero challenge check and matching the entire return matter. A partial frame cannot pass as a complete report.

The saving at equal bus traffic is **125 flip-flops and 45.5% of placed cell area**. Try bit 127, then bit 0 in the viewer. In both recorded runs the changed A report fails, a corrected A can still fill its slot, and a quiet B completes the expected pair.

## What ran

For the [whole collection](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip), extract the archive and open [One Tile](One-Tile.html). The standalone HTML works offline. Its links to other files need the extracted collection. In this folder run the following with Python 3.11 or newer. The second command also requires Icarus Verilog and vvp.

~~~sh
python3 -B replay.py
python3 -B replay.py --all
~~~

Unzip the kit and run `make test` in its `test` folder using Icarus Verilog. A fresh unzip passed. The [saved replay](records/replay.txt) also exercised the buffered source, mapped serial logic, both routed digital netlists and three station builds. Gate simulations are functional. Static timing separately uses extracted wire parasitics.

The small projects agree on 36,666 output cycles each across 684 cases including 529 previous schedules. The fixture checks 5,856 whole output bytes independently and masks the other samples. The [39-step comparison](compare.sv) lets both 128-bit words vary freely on one fixed sequence for A. It checks equality of both designs and the expected A result, with both pass and refusal witnesses.

## What stays outside

An external fixture supplies verified identity, authorization to replace A, history, and observed values. The one-tile controller models erased and written grant bytes with four volatile flags. Reset loses those flags. The manual release marker only drives the checker. The grant exercise can drive a logic output. Nothing here authenticates the pins, signs a packet, establishes optical truth, or stores a household history across power loss. No model weights are on these layouts.

## Unresolved

All three have connected routes, zero final detailed-router and antenna findings, and selected Tiny Tapeout geometry checks. The [scope and known omissions](records/README.md) include an ignored LEF rule family. Full shuttle builds, independent DRC and LVS, multiple timing corners, actual sensing and retained storage remain open. No fabrication or submission occurred. [Source credits](NOTICE.md).
