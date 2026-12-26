# The Sixteenth Turn · PECAN × Ember Core

[**Race the two G1 requests**](The-Sixteenth-Turn.html) · [Hardware](rolling_turn.sv) · [Design and argument](design.md) · [Samples](signals.json) · [Map](MAP.md)

A question from turn 1 arrives while turn 16 has permission to ask. The two requests carry identical question symbols and the same short number, G1. The missing information is **which generation issued that G1**.

## Try it

1. Switch to **Short number only**. The stale request takes the new grant. The current request fails.
2. Select **Full label**. The old request fails and the new one works. A display counter alone reads one in both cases.
3. In the power-cut bench, move from **G15 closed** to **Turn around**. The highlighted position stays at 15. The count now runs backward. Select **Seal G1** and watch the position move to 14.
4. **Cut power** before and after the seal. In the first case a new approval can issue G1 because the earlier G1 was never released. In the second it must use G2. Reboot itself never grants permission.

## What changed

The new controller wraps [This Turn Only](../this-turn-only/README.md). It adds a separate 16-bit generation word for the simulated seat’s amber route. The protected request label grows from 21 to 37 bits. There is one ordinary seat write per approval and one generation write every 15 approvals after the first group. The two words can be written separately. Both still require atomic individual writes.

The full controller ran through 983,040 approvals in sequence. Every current question worked once. All 983,025 previous-generation deliveries and 983,040 duplicates failed. After the last number the gate rejected another funded start, both before and after a reset. An unapproved turn could still run.

## Replay the public experiment

[Download the single-page demo](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/sixteenth-turn/The-Sixteenth-Turn.html) and open it in a browser. Both the short-number control and the full-label experiment use the same recorded synthetic ASK sequence from [This Turn Only](../this-turn-only/signals.json). The previous trained model and its data are unnecessary.

For a fresh hardware simulation, [extract the repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and run from this directory. The first command needs only Python 3.11 or newer. The second also uses Verilator, make, a C++17 compiler, Icarus Verilog, vvp and Yosys on PATH.

~~~sh
python3 -B verify_rollover.py
python3 -B verify_rollover.py --clock
~~~

The quick check validates the published counts, sampled grants and the cut traces embedded in the page. The full run also clocks every grant, exercises the control and power cuts and repeats the solver queries. The two tests count different populations. A display count of one can conceal the wrong request winning.

## Unresolved

What evidence would permit reusing the entire label, even after generation 65535? The present controller stops there. A system with an unobservable delayed copy and an unchanged label cannot distinguish the old request from the new one.
