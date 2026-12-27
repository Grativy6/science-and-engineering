# Three Bits Home map

## Human notes

26 December 2026 · Christopher D. Pang requested publication. Hearthline Engineering prepared a public fixture with synthetic observations, two notes and a numeric-prompt control.

## Routes

- [Replay](Three-Bits-Home.html) · [Guide](README.md) · [Reasoning](design.md) · [Signals](signals.json)
- [Three-bit shelf](tray.sv) · [Paired model](home_lab.sv) · [Clock adapter](home.cpp) · [Synthetic ROM](demo.cpp) · [Verilator runner](model.py)
- [Power and gate bench](tray_tb.sv) · [Protocol runner](protocol.py) · [Formal properties](properties.sv) · [Solver](proof.py) · [Verification](verify_home.py)
- [Two Desks](../two-desks/MAP.md) · [Ember Core](../MAP.md) · [PECAN](../../pecan-chip/MAP.md)

## Checks

Five full hardware trials. The dedicated bench covers 10,000 reports, 2,048 planning inputs, 2,048 prior-value, proposed-value and witness combinations and 672 cut positions. Both numerical counterexamples use the same fixed question route.

## Unresolved

The trusted input and measurement paths, the single-word storage contract and the isolation of the action circuit are assumptions in a digital model.
