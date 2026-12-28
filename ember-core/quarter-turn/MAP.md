# Quarter Turn · map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the two-edge and four-phase schedules, shared deadline, boundary controls and delayed clock experiments.

## Routes

[Start](README.md) · [Viewer](Quarter-Turn.html) · [Data](results.json) · [Replay](verify_quarter.py)

- [Original imports](original.py) · [Section accounting](profile.py) and [driver](sections.inc) · [Scheduler](quarter.py) · [Clock banks](banks.py).
- [Timing](bench.py) and [driver](bench.cpp) · [Separate deadlines](contrast.py) · [Full interval order](order.py) · [Synthesis](structure.py).
- [Limiting words](witness.py) and [driver](witness.cpp) · [Resets and late vetoes](control.py) and [driver](control.cpp).
- [Delayed Q](late.py) and [driver](late.cpp) · [ROM faults](damage.py) and [driver](damage.cpp) · [Viewer binder](page.py) and [template](player.html.in).

## Unresolved

Two-edge operation missed the target. The four-phase comparison assumes ideal clock placement.
