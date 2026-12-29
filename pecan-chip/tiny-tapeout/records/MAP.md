# One Tile records map

28 December 2026 · Hearthline Engineering for Christopher D. Pang. [Methods](README.md) · [Experiment map](../MAP.md)

| Layout | Metrics and hashes | Route and fresh timing import | Source and routed gates |
|---|---|---|---|
| 1×1 | [Metrics](first/metrics.json) · [Hashes](first/pins.json) | [Route](first/route.log) · [Readback](first/readback.log) | [RTL](../src/project.sv) · [Gates](first/final.v.gz) |
| 1×2 | [Metrics](second/metrics.json) · [Hashes](second/pins.json) | [Route](second/route.log) · [Readback](second/readback.log) | [RTL](second/project.sv.gz) · [Gates](second/final.v.gz) |
| 3×2 | [Metrics](eco3/metrics.json) · [Hashes](eco3/pins.json) | [Route](eco3/route.log) · [Readback](eco3/readback.log) | [RTL](eco3/project.sv.gz) · [Gates](eco3/final.v.gz) |

- [Small projects](replay/report.json) · [Bit changes and pulse examples](replay/examples.json) · [Formal run](replay/proof.log.gz) · [Cell models](replay/models.v.gz).
- [Station traces](stationcheck/report.json) · [Cases](stationcheck/cases.json) · [Stimulus](stationcheck/bank.txt.gz) · [Fixture](stationcheck/bench.sv). The station route deck is the parent flow. The final [incremental repair](stationcheck/eco.tcl) starts from its routed database and adds antenna protection.
- [Standalone area](areas.json) · [Comparison controls](variants.json) · [Assembly](station.json) · [With byte interface](bank.json). Each layout folder also has its clock constraints, outline, compressed DEF, SPEF and view data. Empty final antenna and routing marker files are expected.
- [Physical inputs](sources.json) contain provenance and checksums. Replays use saved products. The scripts do not rerun physical placement.

## Unresolved

See the [scope of the physical checks](README.md#unresolved).
