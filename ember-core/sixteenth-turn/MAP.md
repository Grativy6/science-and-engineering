# The Sixteenth Turn map

## Human notes

26 December 2026 · Christopher D. Pang requested publication. Hearthline Engineering ported the experiment to the public ASK and IDLE sequences from This Turn Only. The rollover controller itself is unchanged.

## Routes

- [Open the replay](The-Sixteenth-Turn.html) · [Reproduction steps](README.md#replay-the-public-experiment) · [Protocol and limits](design.md) · [Hardware](rolling_turn.sv)
- [Full lifetime](span.cpp) · [Verilator runner](span.py) · [Interrupted writes and control](seam_tb.sv) · [Icarus runner](seams.py)
- [Solver properties](proof.sv) · [Yosys runner](proof.py) · [Generate a fresh record](record.py) · [Signals](signals.json) · [Verification](verify_rollover.py)
- [This Turn Only](../this-turn-only/MAP.md) · [Ember Core](../MAP.md) · [PECAN](../../pecan-chip/MAP.md)

## Checks

The continuous simulation covered 983,040 successful grants, 983,025 old-label attempts and 983,040 duplicate attempts. The separate cut sweep covered 2,912 schedules across two reader ports and four generation changes. The viewer presents the 344 cases on port A with immediate write acknowledgments. The algebra check covers the slot mapping. The clocked solver test lasts 32 samples from reset at the first rollover. A second query checks display reachability.

## Unresolved

The experiment assumes a protected label attached before delay, exclusive write access, non-rollback memory and individual atomic word writes. Reuse of the entire protected label remains open.
