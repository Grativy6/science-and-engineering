# Tray Windows map

## Human notes

27 December 2026 · Christopher D. Pang asked Hearthline Engineering to publish the tray circuit, measured startup times and independent verification of the interval rules.

## Routes

- [Guide](README.md) · [Play](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/tray-windows/Tray-Windows.html) · [Mathematical argument](design.md) · [Verification](verify_windows.py) · [Results](results.json)
- [Tray generator](windows.sv) · [General ungrouping](bundle.sv) · [Source composition](link.py) · [Structural check](structure.py)
- [Formula comparison](proof.cpp) · [Run](proof.py) · [Private probes](inspect.sv) · [Ordered stream](check.cpp) · [Replay](compare.py)
- [Power and gate trials](system.py) · [Address limits](edges.cpp) · [Limit test](edges.py) · [Viewer](player.html.in) · [Build](page.py)

## Unresolved

The timing is measured in simulated clock edges. Physical clock closure, area, power integrity and further reductions to the initial scan remain open.
