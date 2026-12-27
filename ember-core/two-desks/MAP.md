# Two Desks map

## Human notes

26 December 2026 · Christopher D. Pang requested publication. Hearthline Engineering adapted the experiment to a synthetic memory feature and public numerical inputs.

## Routes

- [Viewer](Two-Desks.html) · [Reproduction](README.md) · [Reasoning](design.md) · [Signals](signals.json)
- [Reader and gate](two_desks.sv) · [Paired processors](desk_lab.sv) · [Simulator](desk.cpp) · [Synthetic coefficients](desk_demo.cpp) · [Runner](clock_pair.py)
- [Relational property](compare.sv) · [Netlist and solver checks](proof.py) · [Protocol bench](desk_tb.sv) · [Control replay](protocol.py) · [Helpers](shared.py) · [Verifier](verify_desks.py)
- [Just the Messenger](../just-the-messenger/MAP.md) · [Ember Core](../MAP.md) · [PECAN](../../pecan-chip/MAP.md)

## Checks

Four paired inputs and two memory controls. The protocol suite checks 10,255 frame-format cases, all 155 single-bit replacements of a live message, 24 cut boundaries, 15 fault locations and two control paths. The two-run induction compares 56 protected state bits.

## Unresolved

A controlled channel for useful learned information needs a separate argument.
