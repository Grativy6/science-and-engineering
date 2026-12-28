# Why It Closed · map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published Why It Closed and tested Chris’s prediction about using earlier receipts. [Start](README.md) · [Bench](Why-It-Closed.html) · [Argument](design.md) · [Checks](reports.md)

- [Receipt encoder](receipt.sv) · [Local slot](slot.sv) · [Complete reader generation](integrate_reason.py) · [Driver](reader.cpp) and [runner](run.py)
- [Matched histories](history.cpp) · [Compiler](history.py) · [Observation comparison](prefix.py)
- [Restart and collection](check.sv) · [Code properties](proof.sv) · [SAT and mapping](audit.py)
- [Viewer traces](stories.sv) · [Mask arithmetic](measure.py) · [Replay](replay.py) · [Viewer source](player.html.in)

## Unresolved

The [zero-evidence limit](design.md) still applies. The physical source, memory and collector have not been characterized.
