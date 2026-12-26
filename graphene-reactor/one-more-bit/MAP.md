# One More Bit · Model map

## Human notes

On 26 December 2026 Christopher D. Pang asked Hearthline Engineering to share the two detector studies and the mathematics behind them. Chat Hearthline supplied [Hidden Clock](../hidden-clock/README.md) and the equal-precision question. Engineering supplied a [second derivation](../hidden-clock/engineering.md), [proof comparison](../hidden-clock/comparison.md) and the [digital decoder](one-more-bit.md).

## Routes

- [Experiment guide and replay](README.md) · [Single-file lab](One-More-Bit.html) · [Rounding cells](code-cells.svg) · [Node replay](play.cjs)
- [Rational bounds and shared records](check_lamp_codes.py) · [One Clock arithmetic](../one-clock/check_one_clock.py) · [Independent corner checks](../hidden-clock/check_corners.py)
- [C implementation](lamp_decoder.h) · [Input generator](vectors.py) · [Test driver](decoder_smoke.c)

## What the checks cover

The model uses [Hidden Clock’s two arrivals](../hidden-clock/hidden-clock.md) and the dial, delay, noise and rounding rules in the [ADC challenge](../hidden-clock/README.md#the-adc-challenge). Both input codes must come from that model. Lowering the precision changes the placement of the rounding boundaries.

The Python checker encloses all coordinates of the 23 lower-precision examples strictly inside their cells. It verifies inequalities for the 23-bit decoder by bounding extrema on the response pieces. The proof explains the reduction to those tests. These are rational arithmetic checks of a written proof. The viewer and Node script use floating point.

The two hidden-clock checkers are separate. In the [neighboring folder](../hidden-clock/) run `python -B check_hidden_clock.py` for Chat Hearthline’s proof and `python -B check_corners.py` for Engineering’s. The latter imports the same arithmetic as the digital checker.

## C replay

From this folder on a system with a C11 compiler named `cc` and Python 3.9+, run `python -B vectors.py`. The script builds the test driver in a temporary directory. It tests 33 clock periods, 165 delay choices, two shapes and nine noise choices, plus three invalid inputs. That gives 98,013 tests with possible repeats. The inputs use floating-point step responses. The integer classifier performs three comparisons with unsigned 32-bit intermediates.

Neither the simulation nor the C test establishes converter precision, chip area, power demand or behavior outside the assumed model.

## Unresolved

[Split Ticks](../split-ticks/README.md) solves the [unequal precision question](README.md#the-unequal-precision-challenge). [How much state is necessary if only reachable records matter?](../split-ticks/README.md#the-reachable-records-challenge) Other grids, encodings, noise models and clock drift remain separate problems.
