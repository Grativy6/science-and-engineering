# Save My Seat map

## Human notes

26 December 2026 · Christopher D. Pang proposed a motherboard that carries messages, a replaceable personal AI module for each family member and a reader that remembers the seat. Hearthline Engineering tested renewal and reader state as a follow-up to [Under One Roof](../under-one-roof/README.md).

## Routes

- [Family motherboard](Save-My-Seat.html) · [Guide](README.md) · [Reader design, proof and limits](design.md)
- [Seat word](reader.py) · [Signed messages](backplane.py) · [Application rubric](rubric.md) · [Test enrollment](evidence/reader.json) · [Mail tray](evidence/mail.json)
- [Persistent desk](desk.py) · [Finite checks](verify.py) · [Alternative 64-bit pack](packing.py)
- [Reader and module interface](seat_reader.sv) · [Integration tests](bench.sv) · [Power cuts](cuts.sv) · [Digital replay](rtl.py)
- [Replay instructions](README.md#replay) · [PECAN](../MAP.md)

## Checks

The reader check covers all 65,536 word patterns, including 43,261 valid records. It compares every older and newer grant in the same 225-grant lifetime on each lamp in seat 2. The 12 signed test exchanges exercise both correct delivery and mismatched routing. The separate packing calculation tests rank and restoration and 1,020 races under the stronger whole-record commitment assumption.

The controller replay checks 791,096 rule vectors, 511 input level sequences, 11,250 cut schedules and 450 clamp cases. These are synthetic fixtures. The storage stub is a simulation model with an explicit hardware boundary. The experiment supplies no real device identities or live credentials.

## Unresolved

The reader owns authority state. Recovery from loss of that reader, enrollment rollover and isolation of the protected request source need separate designs.
