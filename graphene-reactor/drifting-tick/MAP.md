# Drifting Tick map

## Human notes

26 December 2026 · Christopher D. Pang asked how much a clock can change speed as a capacitor drains. Hearthline Engineering tested the two directions independently and revised the detector partition.

## Routes

[Experiment](Drifting-Tick.html) · [Math](drift.md) · [Window certificate](drift.py) · [Voltage coupling](drain.py) · [Alternative controller](retimed.sv) · [Fixture runner](retimed_check.py)

## Checks

Run in a checkout with the neighboring One Clock, No Tables, Lights Out, The Handoff and One More Tick studies in place. The first two use standard Python 3.10 or newer. The last requires Icarus Verilog, vvp and Yosys.

~~~sh
python -B drift.py
python -B drain.py
python -B retimed_check.py
~~~

Four row checks cover the continuous bounds. The direct recurrence verifies the counterexamples and the full-record collision. The rail test checks 42 cases and three powered histories. The final command loads the new partition into a process-local reference and runs the same two bank orientations and eleven schedules used in [The Handoff](../the-handoff/MAP.md#checks). Use the two alternative senders in separate builds. The revised logic cannot resume a pending group from the original partition.

## Unresolved

The linear sensitivity is a hypothesis. Measured clock and signal margins, manufacturing variations and system-level trust remain open.
