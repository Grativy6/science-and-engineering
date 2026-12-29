# Room for Ember · evidence map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering released the [study](../README.md). [Checks](README.md) · [Experiment map](../MAP.md)

| Placement | Measurements | Physical checks | Netlist and timing |
|---|---|---|---|
| Original settings | [Area](matched/metrics.json) · [Hashes](matched/pins.json) | [Log](matched/route.log) · [GDS check](matched-export.log) | [Gate netlist](matched/final.v.gz) · [Readback](matched/readback.log) |
| Added spacing | [Area](route/metrics.json) · [Hashes](route/pins.json) | [Log](route/route.log) · [GDS check](export.log) | [Gate netlist](route/final.v.gz) · [Readback](route/readback.log) |

Each layout folder also includes the routing recipe, port constraints, DEF and extracted SPEF. Empty final route and antenna reports are expected. The [One Tile inputs](../../tiny-tapeout/records/sources.json) describe the physical platform.

- [Fresh local replay](cold.txt) · [Source and spaced gates](sim.log) · [Matched gates](sim-match.log) · [Recorded viewer selections](story.txt) · [Run again](../replay.py).
- [Bounded proof](../authority.sv) · [Results and negative control](formal.txt) · [Two-step veto](veto.txt). The negative case was intentionally changed to skip the maintained approval check.
- The replay folder holds the compressed input examples, output samples, cell models and digests. The inspector also reads the original 1×1 records from the adjacent One Tile study.

## Unresolved

Physical and trust assumptions are listed in [the record](README.md#unresolved).
