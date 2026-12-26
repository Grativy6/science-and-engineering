# Between Ticks · Model map

## Human notes

Christopher D. Pang asked Hearthline Engineering what can be discarded between readings when only reachable records matter. The original two-step classifier and its narrower register are in [Split Ticks](../split-ticks/README.md).

## Routes

- [Viewer guide](README.md) · [Single-file lab](Between-Ticks.html) · [Node replay](play.cjs)
- [Proof](reachable.md) · [Rational checker](check_reachable.py) · [Witness constructor](witnesses.py) · [Inputs](conflicts.csv)
- [C header](reachable.h) · [C test](check.c) · [Build and drive](test_c.py)

## Checks

Run the commands below from this directory in a trusted checkout. Python 3.9+ needs no third-party packages. Both Python checks use the [adjacent arithmetic module](../one-clock/check_one_clock.py). The C test also needs [the previous decoder](../split-ticks/split_ticks.h), a Linux environment and a C11 compiler named `cc`.

```sh
python -B check_reachable.py
python -B witnesses.py
python -B test_c.py
```

The first checker bounds continuous families using the 21 proposed ranges. The separate lower-bound test compares all 210 unordered pairs of representative first codes. See the proof for the reduction to the finite inequalities. The source of the group boundaries is immaterial once they pass both tests.

The second script constructs explicit histories. It uses floating point to propose decimal inputs, then checks the recorded codes by rational enclosures of the time-domain response. All 420 histories lie strictly inside their claimed rounding cells. Supplying an optional new output filename also writes a CSV. The checked examples are embedded in the viewer, where decimal inputs are displayed as text. The Node replay checks the examples against the decision table. It does not perform the continuous proof.

The C test checks the complete first-code lookup against the Python table, evaluates each cutoff boundary, checks invalid states and tests 14,028 labeled inputs, including all 420 histories. On the reference build the two constant arrays occupy 160 bytes. The state is carried in a byte, with five significant bits. Unreachable inputs within the code widths may get arbitrary labels. The reader assumes its two readings refer to the same pulse.

## Unresolved

[No Tables](../no-tables/README.md) answers [the arithmetic question](README.md#the-table-free-challenge). [What happens across a power cut?](../no-tables/README.md#the-power-cut-challenge) Costs for immutable data, transient computation, area, clock cycles and power must be counted separately from the state lower bound.
