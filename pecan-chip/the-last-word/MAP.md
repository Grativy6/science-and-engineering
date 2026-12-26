# The Last Word map

## Human notes

26 December 2026 · Christopher D. Pang asked how to replace the household reader without duplicating grants. Hearthline Engineering developed this simulation after [Save My Seat](../save-my-seat/README.md).

## Routes

- [Explore the handoff](The-Last-Word.html) · [Guide](README.md) · [Assumptions and proof](design.md)
- [Dock model](dock.py) · [Signed household transfers](transfer.py) · [Application rubric](rubric.md) · [Enrollment](evidence/enrollment.json) · [Test receipts and requests](evidence/exchange.json)
- [State checks](verify.py) · [Hardware](dock_owner.sv) · [Fixture](bench.sv) · [RTL replay](rtl.py)
- [Replay instructions](README.md#replay) · [PECAN](../MAP.md)

## Checks

The Python replay compares the signed source manifest with the frozen image and the target acknowledgement. It exercises 108 delivery combinations, 65,536 selector, port and generation cases, and 3,048 four-seat copy orders. The fixed-grant search follows A to B to A. A stale backup deliberately shows a duplicate when the live comparison is removed.

The digital fixture checks 8,128 unequal bank comparisons and 2,286 interruption schedules across 127 transfers. Storage, quiescence, port identity and attestation use explicit fixture contracts. All identities are synthetic and all cuts are simulated.

## Unresolved

The surviving dock is trusted. Replacing it without a second live authority needs a separate protocol.
