# One Tile map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published this feasibility study on the [PECAN bench](../resident-interlock/README.md). [Introduction](README.md) · [Open offline](One-Tile.html) · [Measurement guide](records/README.md)

## Routes

- [Template](tile.in) and [viewer builder](viewer.py) render cell positions, top-level routed metal, three area budgets and the 128 recorded challenge changes.
- [Source ZIP](PECAN-Tile-Source.zip) · [SystemVerilog](src/project.sv) · [Pin protocol](docs/info.md) · [Metadata](info.yaml) · [Configuration](src/config.json) · [Testbench](test/tile_tb.sv) · [Pin traffic](test/stimulus.txt).
- [Functional replay](replay.py) · [Bounded comparison](compare.sv) · [Yosys script](compare.ys) · [Trace and layout records](records/MAP.md).
- [Same Socket](../resident-interlock/socketlab.md) explains replacement. [Six-tile station](station.md) describes the wider experiment.

| Project | Layout | Pin abstract |
|---|---|---|
| One rotating copy | [GDS](layouts/1x1/tt_um_pecan.gds) | [LEF](layouts/1x1/tt_um_pecan.lef) |
| Two copies | [GDS](layouts/1x2/tt_um_pecan.gds) | [LEF](layouts/1x2/tt_um_pecan.lef) |
| Station | [GDS](layouts/3x2/tt_um_pecan_station.gds) | [LEF](layouts/3x2/tt_um_pecan_station.lef) |

## Unresolved

This is an offline layout and digital simulation study. See [external assumptions](README.md#what-stays-outside) and [physical checks still open](records/README.md#unresolved).
