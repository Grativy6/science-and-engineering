# Both Edges · route map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the two clocking choices, both divider controls, measured schedules and arithmetic bounds.

## Routes

[Start](README.md) · [Viewer](Both-Edges.html) · [Results](results.json) · [Replay](verify_edges.py)

- [Build and handoff](edges.py) uses the unchanged [guide](../pocket-guide/guide.py), [radix-4 divider](divide.inc) and [opposite-edge storage](ddr.py).
- [Timing](bench.py) and [driver](bench.cpp) · [Original divider control](contrast.py) · [Local digit checks](digits.py) and [oracle](digit.cpp).
- [Logical traces and interruption](control.py) with [driver](control.cpp) · [Ordered scan](order.py) · [Single-bit tests](damage.py) with [injector driver](damage.cpp).
- [Storage and logic](structure.py) · [Single-edge lower bound](bounds.py) · [Evidence binder](page.py) and [viewer source](player.html.in).

## Unresolved

Realizable clock frequency, safe physical timing and a sub-1,024-step architecture remain open.
