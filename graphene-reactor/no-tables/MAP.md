# No Tables · Model map

## Human notes

Christopher D. Pang proposed removing the two stored arrays while keeping the five-bit register. He then asked for a small output tag with continuity and suggested building a fixed identity into the hardware. Hearthline Engineering implemented both arithmetic alternatives and an in-session receipt.

## Routes

- [Guide](README.md) · [Offline lab](No-Tables.html) · [Node replay](play.cjs) · [Receipt diagram](turn.svg)
- [Mathematics](arithmetic.md) · [Rational checker](check_arithmetic.py) · [Receipt model](nametag.md)
- [C header](arithmetic_ticks.h) · [Object entry points](entry.c) · [Test driver](driver.c) · [Build and test](test_build.py)
- [Hardware](five_bit.sv) · [Tagged wrapper](tagged_ticks.sv) · [Interface fixture](interface.sv) · [Receipt fixture](tags.sv) · [Simulation and synthesis script](rtl.py)

## Checks

Run these commands from this directory in a trusted checkout. Python 3.9+ uses the standard library. The first command also needs the neighboring [One Clock arithmetic](../one-clock/check_one_clock.py).

```sh
python -B check_arithmetic.py
python -B test_build.py
python -B rtl.py
```

The rational checker generates all 21 and 31 intervals from short arithmetic rules. It checks strict outward bounds for every interval. The continuous reasoning is in [the proof](arithmetic.md). The [21-state lower bound](../between-ticks/reachable.md) still applies. The checker can enumerate rows even though the deployed designs hold no arrays.

The C comparison requires Linux, a C11 compiler, GNU binutils and the neighboring [Between Ticks](../between-ticks/) and [Split Ticks](../split-ticks/) folders. Run with `--asm` to inspect the generated code. It compares all 4,194,304 first codes, cutoff edges, invalid inputs and 14,028 labeled cases under two optimization settings. The object inspection targets GCC on x86-64. Other toolchains can lower arithmetic in different ways and may require adjusting the inspection. On GCC 13.3 the arithmetic versions had no data sections with contents.

The hardware replay requires Icarus Verilog, vvp and Yosys on the path. It checks the 31-state path. A separate test-only reference built from the Python ranges is compared to the arithmetic logic by a Boolean equivalence check over all binary first codes and all register values. The sequential test applies 122 transactions with stalls and simultaneous offers and checks reset in all 31 active states. The output test runs 38 frames across three instances. It exercises repeated results, detector resets, session restarts and duplicate source IDs.

Generic synthesis with Yosys 0.33 and ABC disabled gave five flip-flops for the bare controller. The tagged design used six. The 1, 4, 8, 16 and 32-bit source labels became constant wires. Each tagged variant used 1,485 generic cells on that build. A generic count does not determine manufacturing cost, timing or power. FPGA logic primitives, which are sometimes called LUTs, are distinct from the cut-point tables removed here.

## Unresolved

[Lights Out](../lights-out/README.md) answers [the power-cut question](README.md#the-power-cut-challenge) under an explicit storage and channel model. [What if the measurement is still in progress?](../lights-out/README.md#the-interrupted-measurement-challenge) The original tagger itself remains volatile.
