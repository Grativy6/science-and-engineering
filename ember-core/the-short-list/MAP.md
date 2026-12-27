# The Short List map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the one-lane readers, a two-bit receipt guard and the [eight-experiment replay](verify_list.py).

## Routes

- [Start](README.md) · [Viewer](The-Short-List.html) · [Measurements](results.json) · [Release record](../room-to-spare/README.md)
- [Math](design.md) · [Assembly](assemble_list.py) · [Narrow groups](narrow.inc) · [Crate jumps and thresholds](jump.inc) · [Unpack](unpack.inc)
- [Ordered streams](streams.py) · [Full boots](boots.py) · [Deep loads](edges.py) · [Owner movement](continuity.py) · [Circuit cost](cost.py)
- [Threshold check](thresholds.py) · [All crate leaves](oracle.py) · [Test port](leaf_probe.sv)
- [Guard model](receipts.md) · [RTL](next_receipt.sv) · [Runner](receipts.py) · [Transition port](port_probe.sv) · [Exhaustive inputs](transitions.cpp)
- [Connected reader](route_test.sv) · [Scenario driver](route_test.cpp) · [Data checks](page.py) · [Player source](player.html.in)

## Unresolved

Can an upstream buffer keep a receipt fresh when sender and reader restart separately?
