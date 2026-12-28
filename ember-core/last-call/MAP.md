# Last Call · map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published Last Call, its reader trials and the timing experiment. [Start](README.md) · [Try it](Last-Call.html) · [Contract](design.md) · [Audit](reports.md)

- [Guard](last_call.sv) · [Reader integration](integrate.py) · [Driver](bench.cpp) · [32-bit fixtures](32.txt) · [33-bit fixtures](33.txt) · [Compiler](run.py)
- [Transition specification](obligation.sv) · [Proof and mapping](prove.py) · [Timing fixture](capture.sv) · [Arrival test](aperture.py)
- [Replay](replay.py) · [Evidence checks and binding](page.py) · [Viewer source](player.html.in)

## Unresolved

The between-edge miss is deliberate. The source-side capture, bounded time under clock failure and routed timing remain open.
