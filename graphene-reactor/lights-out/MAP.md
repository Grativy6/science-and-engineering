# Lights Out · Model map

## Human notes

Christopher D. Pang asked whether the turn of the detector’s fixed source tag could survive a power cut. Hearthline Engineering built the simulated receipt link and checked the case where the reply disappears after acceptance.

## Routes

- [Guide](README.md) · [Single-file simulator](Lights-Out.html) · [One-cell diagram](one-change.svg)
- [Model and argument](lights-out.md) · [Python transition system](lights_out.py) · [Viewer graph check](graph.py)
- [SystemVerilog controller](durable_tag.sv) · [Fault fixture](link_tb.sv) · [Storage property](proof.sv) · [Run RTL checks](rtl.py)

## Checks

Use Python 3.10+ from this folder. The first three commands need only the standard library. The last uses Icarus Verilog, vvp and Yosys from the path.

```sh
python -B lights_out.py demo
python -B lights_out.py check
python -B graph.py --check
python -B rtl.py
```

The model starts with the two records blank. In addition to both controllers, the audit tracks a separate observer of sender commits, receiver acceptances and whether the sender is one record ahead. It explores the finite graph until no new state appears. It checks that a duplicate cannot become a new acceptance and that an acknowledged result is durable.

There are 180 reachable states. There are eight base actions per state. At 112 combinations of state and reset, a losing endpoint is writing a byte. The model replaces that action with all 256 possible single-byte survivors. This yields 180 × 8 + 112 × 255 = **30,000 transitions**, including 28,672 torn writes. Counts describe test coverage. They are not fault probabilities.

After faults stop, with no further submissions and immediate successful progress, every examined state settles in at most ten model steps. This is a bound on a specific progress schedule. The [argument](lights-out.md#why-this-works) specifies the more general progress assumptions. The browser groups the byte outcomes by their decoded value and uses the same 180-state system.

The clocked RTL can advance both ends on one edge. It is tested separately. The fixture includes 1,248 seeded interruption trials and 12 repeated-result trials. A Boolean equivalence check covers the write selector for all old images and legal next receipts. It establishes the one-change property, safe publication and convergence of that selector. It does not establish a cycle-by-cycle correspondence between the entire Python model and the RTL.

The storage and power adapters, detector, physical channel and external effects are outside the synthesized controller. No live power interruption or analog characterization was performed.

## Unresolved

[The Handoff](../the-handoff/README.md) addresses [the interrupted measurement](README.md#the-interrupted-measurement-challenge). [How can we protect the sensor itself?](../the-handoff/README.md#the-hold-up-challenge) The link still needs independent storage and a channel that excludes stale copies after wraparound.
