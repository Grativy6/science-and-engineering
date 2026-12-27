# The Eighth Turn · route map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the eight-route readers, the tick 17 experiment and the conditional cost bound.

## Routes

[Start](README.md) · [Viewer](The-Eighth-Turn.html) · [Measured and calculated results](results.json) · [Replay](verify_eight.py)

- [Design](design.md) explains how to keep the original format and which result is only a bound.
- [Assembly](eight.py) specializes [Four Paths](../four-paths/paths.py) in temporary build directories. [Address cuts](address8.py) come from [old order](layout.cpp). [Single-lane walk](walk.sv) chooses a range.
- [Clock](boots.py) · [Structural cost](cost.py) · [Ordered walk](streams.py) and [driver](join.inc) · [Reserved prefixes](gaps.py) and [driver](gaps.cpp).
- [Width proof by enumeration](widths.py) · [Clocked sums](halve.py) with [probe](halve.sv) and [reference](halve.cpp) · [Old endpoints](depth.py), [new endpoints](seams.py) and [owner test](depth.cpp).
- [Boundaries and faults](edges.py) · [Too short](early.py) · [Private pairs](pairs.py) · [Veto and tag](carry.py) · [Moving owners](continuity.py).
- [16 and 17](sample.py) with [driver](sample.cpp) · [Conditional lower bound](bounds.py) · [Viewer binder](page.py) and [template](player.html.in).

## Unresolved

The deadline holds in the simulated clock model. Real timing, confidentiality outside the declared digital boundary and cheaper restart arithmetic remain open.
