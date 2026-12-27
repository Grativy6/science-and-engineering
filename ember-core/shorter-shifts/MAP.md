# Shorter Shifts map

## Human notes

27 December 2026 · Christopher D. Pang asked Hearthline Engineering to publish this experiment after testing a half-million-tick target with fewer than eight phase lanes.

## Routes

- [Start and replay](README.md) · [Offline viewer](Shorter-Shifts.html) · [Arithmetic](design.md) · [Eight papers and a test](walk.md)
- [Front circuit](fold.sv) · [Source assembly](compose.py) · [Previous decoder](../under-a-million/phase.sv)
- [Schedule](count.py) · [Ordered stream](streams.py) · [Complete boots](boots.py) · [Boundaries](edges.py) · [Structural checks](cost.py)
- [Mirror endpoints](twins.py) · [Order comparison](order.py) · [Counterfactual test](order.cpp)
- [Measured data](results.json) · [Rebuild](verify_shifts.py) · [Viewer generator](page.py) · [Template](player.html.in)

## Unresolved

One compact lane missed the target here. The compact two-lane design adds combinational depth. Physical timing remains unmeasured.
