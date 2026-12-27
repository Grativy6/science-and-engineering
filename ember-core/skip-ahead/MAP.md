# Skip Ahead map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the model, the independent crate check and the simulation results.

## Routes

- [Start](README.md) · [Play](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/skip-ahead/Skip-Ahead.html) · [Rule and proof](design.md) · [Verification](verify_skip.py) · [Results](results.json)
- [Crate circuit](skip.sv) · [Assembly](assemble.py) · [Block replay](compare.py) · [Power and permissions](restart.py) · [Structural check](netlist.py)
- [Candidate pins](probe.sv) · [Independent enumeration](enumerate.cpp) · [Replay](exhaust.py) · [Same integer, two formats](word.py)
- [Player template](bench.html.in) · [Player check](page.py) · [Original hardware](../first-light/MAP.md)

## Unresolved

The simulation does not determine a real clock limit, physical memory integrity, information exposure on private buses or device energy.
