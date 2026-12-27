# The Lending Library map

## Human notes

26 December 2026 · Christopher D. Pang asked for publication of the fact library. Hearthline Engineering prepared this public simulation with synthetic data and a portable controller build.

## Routes

- [Viewer](The-Lending-Library.html) · [Guide](README.md) · [Stored signals](signals.json) · [Design and limits](design.md)
- [Tool logic](recipes.sv) · [Controller](librarian.sv) · [Paired model](library_lab.sv) · [Clock driver](library.cpp) · [Synthetic data](demo.cpp) · [Model build](model.py)
- [Controller pins](controller.cpp) · [Build](build_control.py) · [Simulator](device.py) · [Permission sweep](sweep.py) · [Independent arithmetic](reference.py)
- [Properties](checks.sv) · [Solver and dependency walk](proof.py) · [Whole release verification](verify_library.py)
- [Three Bits Home](../three-bits-home/MAP.md) · [Ember Core](../MAP.md) · [PECAN](../../pecan-chip/MAP.md)

## Checks

The mask table covers six tools and all 1,024 allow or deny combinations for each. The numerical sweep includes all 1,024 min/max corners and 512 seeded additional banks across six calculations. The fixture checked 126 revocation or deletion sequences with restoration, 660 power cuts, 58 mismatched or unsupported selectors and 24 stops. The combinational check covers arbitrary record bits. The temporal release query covers 16 samples. A separate witness shows a valid Dispatch pulse is reachable.

## Unresolved

The circuit assumes trusted controls, typed inputs, atomic record writes and separate outputs. Recalling previously displayed answers and limiting inferences are distinct problems.
