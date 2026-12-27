# Sixteen Doors · route map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the sixteen-route readers, one-lane residue arithmetic and endpoint controls.

## Routes

[Start](README.md) · [Viewer](Sixteen-Doors.html) · [Data](results.json) · [Replay](verify_doors.py)

- [Build](doors.py) specializes [the previous circuit](../the-eighth-turn/eight.py) in a fresh directory. [Work boundaries](limits.py) and [word limits](layout.cpp) are computed before synthesis.
- [Walker](walk.sv) · [Residue arithmetic](stripe.inc) · [Tray unrank](narrow.inc).
- [Scalar check](widths.py) · [Clocked subtotals](halve.py) with [test port](halve.sv) and [oracle](halve.cpp) · [Spare endpoints](depth.py) and [driver](depth.cpp).
- [Full interval order](streams.py) and [joins](join.inc) · [Timing](boots.py) · [Structure](cost.py) · [Boundaries](edges.py) · [Reserved prefixes](gaps.py) and [driver](gaps.cpp).
- [One tick short](early.py) · [Private deadlines](sample.py) and [driver](sample.cpp) · [Paired traces](pairs.py) · [Vetoes and tags](carry.py) · [Moving owners](continuity.py).
- [Measured-data checks](page.py) bind the [offline template](player.html.in).

## Unresolved

The test fixtures cover declared digital observations. Physical implementation and a minimum achievable latency are open.
