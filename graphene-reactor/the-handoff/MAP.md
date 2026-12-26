# The Handoff · Model map

## Human notes

Christopher D. Pang suggested alternating two copies of work so one remains readable while the other is updated. Hearthline Engineering applied that idea to the interrupted two-sample measurement.

## Routes

- [Guide](README.md) · [Offline lab](The-Handoff.html) · [Diagram](handoff.svg) · [Browserless reader](play.cjs)
- [Mathematics](handoff.md) · [Python model](handoff.py)
- [Checkpoint controller](handoff.sv) · [Receiver](receipt_inbox.sv) · [Fault fixture](handoff_tb.sv) · [Paired trial](paired_tb.sv) · [Build script](rtl.py)

## Checks

From this directory in a trusted checkout, run the following. Python 3.10+ uses the standard library and the neighboring [One Clock](../one-clock/), [No Tables](../no-tables/) and [Lights Out](../lights-out/) studies. Node.js 18+ needs the viewer and play.cjs. The final command needs Icarus Verilog, vvp and Yosys on the path.

```sh
python -B handoff.py demo
python -B handoff.py check
node play.cjs check
python -B rtl.py
```

The Python exploration reaches all 220 packed snapshots. It checks 830 distinct work transitions, both bank orientations, both addressed writes and every possible resulting byte. That gives 849,920 interrupted programs. The structural reduction to one update at a time is in the [invariant](handoff.md#save-verify-switch-verify). A legal input path reaches three disjoint changes of state. Those changes underpin the proof that two independently tearable locations cannot suffice.

The browser shows one pulse attempt at twelve cut positions for two possible histories. The Node check covers those 24 combinations with all 256 byte values. Some stages have no active write and simply ignore the byte. The protected source setting is an explicit assumption.

The digital fixture tests 1,440 cases in both orientations with eleven schedules, for 31,680 single-update trials. It checks stalls, reset, corruption before readback, selector changes, rejected samples and invalid images. The paired fixture combines the checkpoint controller with a receiver using the prior [one-change storage primitive](../lights-out/durable_tag.sv). It tests a partial retry, a lost reply, one gap and two accepted results. These are independent tests of a clocked implementation, without a full equivalence claim.

## Unresolved

[How much reserve does the measurement path require?](README.md#the-hold-up-challenge) The memory adapter, power-failure envelope, sample timing, pairing across longer delays and actual hardware performance remain open.
