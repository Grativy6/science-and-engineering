# Against the Clock · map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the Quarter Turn timing comparison, scripts and gate checks. [Start](README.md) · [Viewer](Against-the-Clock.html) · [Design](design.md) · [Reports](reports.md) · [Audit](verify_timing.py)

## Routes

28 December 2026 · While preparing [On the Wire](../on-the-wire/MAP.md) for Christopher D. Pang, Hearthline Engineering repaired the shared [setup script](prepare.py). A duplicated command block prevented import. The comparison now checks the supplied library against its pin. Recorded measurements are unchanged.

- [Preparation and coarse synthesis](prepare.py) · [Division mapping](arithmetic.v) and [checks](verify_div.py) · [Yosys and ABC](direct.py).
- [OpenSTA driver](timing.py) · [Clock checks](check_edges.py) and [four-register control](four.v) · [Complete sequence](analyze.py).
- [Fanout](fanout.py) · [Short path to armed](hold.py) · [Common reset branch and checks](margin.py).
- [Mapped replay](logic.py) and [bit-parallel evaluator](logic.cpp) · [Record export](retain.py) · [Arithmetic audit](audit.py).
- [Viewer binder](page.py) · [Template](player.html.in).

## Unresolved

These are device-independent research estimates from an unplaced circuit.
