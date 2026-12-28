# Pocket Guide · route map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the single-lane reader with a 192-byte read-only guide and preserved the table-free baseline.

## Routes

[Start](README.md) · [Viewer](Pocket-Guide.html) · [Data](results.json) · [Replay](verify_guide.py)

- [Source bridge](base.py) imports the earlier [builder](../sixteen-doors/doors.py). [Profile](profile.py) and [clock driver](profile.cpp) measure available stops. [Two markers per door](image.json) are packed by [the new builder](guide.py) into [the walker](walk.inc).
- [Whole stream](order.py) and [join check](join.inc) · [Start and interruption](timing.py) · [Synthesis](structure.py).
- [Same route](inside.py) and [three owners](inside.cpp) · [Other routes](pairs.py) · [Memory faults](damage.py) and [driver](damage.cpp).
- [Endpoints](edges.py) · [One edge short](early.py) · [Reserved numbers](gaps.py) and [driver](gaps.cpp) · [Recovery](depth.py) and [driver](depth.cpp).
- [Veto restart and tag checks](carry.py) · [Owner movement](continuity.py) · [Data binder](page.py) and [template](player.html.in).

## Unresolved

Only the two-marker ROM was synthesized and clocked. Other memory sizes in the viewer use a cost model.
