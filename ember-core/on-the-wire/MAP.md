# On the Wire · map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the six-reader layout comparison, offline explorer and replay evidence. [Overview](README.md) · [Viewer](On-the-Wire.html) · [Timing](method.md) · [Checks](reports.md)

- [Verifier](verify.py) · [Measurements](measurements.zip) · [Calculated results](results.json) · [Scoring](score.py) · [Timing parser](read_times.py)
- [Template](player.html.in) · [Page builder](page.py) · [Wire mapping](geometry.py)
- [Upstream pins](sources.json) · [Rebuild](rebuild.py) · [Netlist](restore.py) · [Clock tracing](clocks.py)
- [Environment](common.tcl) · [Placement](place.tcl) · [Clock trees](clock.tcl) · [Global routing](global.tcl) · [Sizing](strengthen.tcl)
- [Detailed routing](detail.tcl) or [after sizing](detailed.tcl) · [Repair prep](reroute.py) · [Repair](reroute.tcl) · [Extraction](extract.tcl)
- [Timing](measure.tcl) · [Periods](bracket.py) · [Reread](trial.tcl) · [Gate replay](replay.py) · [Connectivity](connectivity.py)

## Unresolved

Clock generation, process variation, layout sensitivity and the cost of observing private signals remain open.
