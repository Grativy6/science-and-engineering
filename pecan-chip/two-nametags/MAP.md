# Two Nametags map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering tested 128-bit unit labels and batch costs. [Overview](README.md) · [Recorded tests](records/MAP.md) · [Resident bench](../resident-interlock/Bench.html)

## Routes

- [Inspector](Two-Nametags.html) · [Template](tags.in) · [Builder](view.py). Read the [tag pins](pins.md) and [resident pins](ember.md) together.
- [Fixed readout](badge.sv) · [Common reader](companion.sv) · [Mask test](mask_tb.sv) · [Bus peer](bus_tb.sv) · [Source kit](Two-Nametags-Source.zip).
- [Generate one assigned variant](issue.py) · [Host batch data](batch.py) · [Measured examples](records/batches.json).
- The complete sources use the same top module. Select only one per build.

| Variant | Source | Matched layout | Padded layout |
|---|---|---|---|
| Amber | [RTL](amber/project.sv) | [GDS](matched/amber/tt_um_pecan_badge.gds) · [LEF](matched/amber/tt_um_pecan_badge.lef) | [GDS](amber/tt_um_pecan_badge.gds) · [LEF](amber/tt_um_pecan_badge.lef) |
| Blue | [RTL](blue/project.sv) | [GDS](matched/blue/tt_um_pecan_badge.gds) · [LEF](matched/blue/tt_um_pecan_badge.lef) | [GDS](blue/tt_um_pecan_badge.gds) · [LEF](blue/tt_um_pecan_badge.lef) |
| Reader | [RTL](companion/project.sv) | [GDS](matched/companion/tt_um_pecan_badge.gds) · [LEF](matched/companion/tt_um_pecan_badge.lef) | [GDS](companion/tt_um_pecan_badge.gds) · [LEF](companion/tt_um_pecan_badge.lef) |

## Unresolved

The reader gets its number from an attached component. The [remaining physical questions](README.md#unresolved) are separate from the digital readout tests.
