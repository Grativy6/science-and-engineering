# Two Nametags · record map

28 December 2026 · Christopher D. Pang requested publication. Hearthline Engineering assembled the [study](../README.md) and [evidence](README.md).

| Design | Original placement settings | Padded settings |
|---|---|---|
| Amber | [Metrics](matched/amber/metrics.json) · [Route](matched/amber/route.log) | [Metrics](amber/metrics.json) · [Route](amber/route.log) |
| Blue | [Metrics](matched/blue/metrics.json) · [Route](matched/blue/route.log) | [Metrics](blue/metrics.json) · [Route](blue/route.log) |
| Companion | [Metrics](matched/companion/metrics.json) · [Route](matched/companion/route.log) | [Metrics](companion/metrics.json) · [Route](companion/route.log) |

Each folder also has pin and artifact hashes, fresh timing readback, compressed DEF, SPEF and gate netlists. Empty final antenna and route marker reports are expected. The same [SKY130 inputs](../../tiny-tapeout/records/sources.json) support these builds. [Credits](../../tiny-tapeout/NOTICE.md).

- [Matched exports](exact.log) · [Matched Blue](exactblue.log) · [Padded exports](layouts.log) · [Layout files](../MAP.md).
- [Read results](exactread.txt) · [Earlier traces](exactcompare.txt) · [Selector and control](formal.txt) · [Batch records](batches.json).
- [Recheck](../replay.py) reruns the saved examples with the earlier Room for Ember test data. [Proof driver](../formal.py) uses Yosys separately.

## Unresolved

This experiment assigns a layout or a companion label. Per-die personalization and the assumptions of the assembly remain separate questions.
