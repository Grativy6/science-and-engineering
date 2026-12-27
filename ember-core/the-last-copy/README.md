# The Last Copy · PECAN and Ember Core

[**Play the sweep**](The-Last-Copy.html) · [The proof and its limit](argument.md) · [Barrier](barrier.sv) · [Connected circuit](last_copy.sv) · [Checks](MAP.md) · [Map](MAP.md)

Can PECAN prove every earlier request is gone before generation 65,535 returns to zero? The six-store circuit gives a conditional proof. A hidden backup demonstrates its limit.

## Try it

1. Start with **All connected**. At edge 13 the reader has verified six erasures. Press **+**. The generation becomes zero. Another human approval is still needed.
2. Try **Spare offline**. The approval cannot be inferred from the other five stores. Reconnecting by itself cannot authorize a wrap.
3. Try **Erase failed** and **Last bit returns**. In the latter trial all six readbacks passed. A bit reappeared before the write, so PECAN refused it.
4. Under **What if there’s a seventh copy?**, switch between the two histories. They have identical visible signals through the wrap. In the second trial the testbench restores an untracked request afterward. The old copy spends the new grant. Both trials display the same question once.

The paired histories are a separate experiment from the sweep controls. The replay is offline and uses measured simulation records.

## What we built

A request can be stored in the source outbox, wire buffer, relay queue, retry cache, reader inbox or spare reader. Each has one 155-bit slot. A hardware interlock can prevent further traffic, reset the reader, clear every slot, read back every bit and recheck all six at the generation write. A missing location or failed check leaves the system closed.

The [earlier controller](../sixteenth-turn/README.md) still stops at 983,040 reservations. The new circuit surrounds that controller and permits reuse only while isolated. The unchanged seat word is already positioned correctly for generation zero. The wrap itself grants no permission.

Two full traversals plus one new G1 used 1,966,081 grant reservations. Only the first grant of each pass displayed a question. The other turns were ended deliberately. We also tried 6,016 cuts around the wrap, every combination of six occupied and six available stores, and all 930 possible single-bit remnants.

## Reproduce the experiment

[Download The Last Copy](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-last-copy/The-Last-Copy.html) to play in a browser. The hardware uses the [public synthetic ASK sequence](../this-turn-only/signals.json). No model or training data is required. The negative control deliberately restores a record through a testbench injection that is absent from the circuit.

From an [extracted repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip), run these commands in this folder. The first uses Python 3.11 or newer and checks the saved results and page. The second rebuilds all three experiments using Verilator, a C++17 compiler, make, Icarus Verilog, vvp and Yosys on PATH.

~~~sh
python3 -B verify_copy.py
python3 -B verify_copy.py --clock
~~~

The proof uses temporal induction on the barrier and the six storage slots. A separate 24-sample query requires a reachable path through a full store, a wrap and a new write. A second bounded query checks 32 samples of the erase sequence. The solver is checking a digital design under the [stated assumptions](argument.md).

## Unresolved

An externally restored packet is outside the guarantee. A real design has to account for the bridge, inaccessible devices, old hardware, internal queues, stored images and every other path capable of supplying a previously authorized request. Where coverage is uncertain, keep full-label reuse disabled. Power loss, media failure and physical erasure were simulated only.
