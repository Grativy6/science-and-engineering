# The Last Copy map

## Human notes

26 December 2026 · Christopher D. Pang requested publication of this experiment. Hearthline Engineering adapted the test data to the synthetic ASK frame from This Turn Only.

## Routes

- [Offline replay](The-Last-Copy.html) · [Guide](README.md) · [Conditional proof](argument.md) · [Recorded signals](signals.json)
- [Barrier and six stores](barrier.sv) · [Connected circuit](last_copy.sv) · [Previous counter](../sixteenth-turn/rolling_turn.sv)
- [Two full traversals](laps.cpp) · [Verilator runner](laps.py) · [Power and restoration tests](fault_tb.sv) · [Icarus runner](faults.py)
- [Symbolic properties](proof.sv) · [Yosys driver](proof.py) · [New records](record.py) · [Verification](verify_copy.py)
- [Ember Core](../MAP.md) · [PECAN](../../pecan-chip/MAP.md)

## Checks

The first run reached 1,966,081 reservations, two complete generation wraps and three legitimate displays. The second combined 4,096 occupancy and availability cases, 6,016 interrupted histories, 930 single-bit remnants, 84 disconnects and the hidden-copy control. The proof record covers temporal induction, a positive witness and a bounded strobe check. The 84 viewer rows cover four histories of 21 clock samples each.

## Unresolved

No proof about this inventory can exclude an additional route into the stores. The hidden-backup trial makes that problem observable.
