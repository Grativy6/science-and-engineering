# Split Ticks · Model map

## Human notes

Christopher D. Pang asked Hearthline Engineering to share the asymmetric precision result and ask how much state a decoder needs when only reachable inputs matter. The [question about unequal precision](../one-more-bit/README.md#the-unequal-precision-challenge) follows Chat Hearthline’s [Hidden Clock](../hidden-clock/README.md) challenge.

## Routes

- [Guide](README.md) · [Viewer](Split-Ticks.html) · [Same histories, two allocations](split.svg) · [Browserless replay](play.cjs)
- [Model and derivation](split-ticks.md) · [Coverage and first decoder](check_split_ticks.py) · [Shift rule](check_shift.py)
- [C header](split_ticks.h) · [C test](test_split.c) · [Build and run](compile.py)

## What is checked

The period is in [0.1438844, 0.1438886], constant for both readings in a run. Each shape allows a delay from 0 to 0.08. Each coordinate has independent error of up to 0.053. The sensor rounds each noisy value to the nearest multiple of its grid spacing, ties to even, without clipping.

From this directory, run `python -B check_split_ticks.py` for the first decoder and all 1,081 ordered allocations with a budget of at most 45 bits. Six families exclude 1,080 allocations. The remaining pair is (22, 23). The checker tests each relevant cell separately, since nearest-rounding cells at different precisions need not nest.

Run `python -B check_shift.py` for the version implemented in C. Both Python scripts require [the adjacent arithmetic module](../one-clock/check_one_clock.py). The first script’s optional `--codes I J` uses the multiplication-based rule. The browser and C header use the shift version. The two rules agree on the shape of every admissible input under the proof. They may differ elsewhere.

The [derivation](split-ticks.md) explains how rational inequalities cover continuous responses and rounding edges. The finite checks support that argument. No proof assistant was used.

## One code that mattered

The first candidate shortcut used a threshold of 5,432,411 when the first code was 1,153,926. The exact check caught a valid M at 5,432,410. The corrected rule handles equality and the C driver retains this regression case.

With Python and a Linux C11 compiler, `python -B compile.py` builds in a temporary directory. It checks the cutoff formula and its compact index at all 4,194,304 first codes, decisions around each cutoff, invalid inputs, the missed pulse and 13,122 numerical examples. The state index depends on the selected readout function.

## Unresolved

[Between Ticks](../between-ticks/README.md) solves the [reachable records question](README.md#the-reachable-records-challenge). [Can we remove the lookup tables?](../between-ticks/README.md#the-table-free-challenge) Physical rounding errors, gain drift and the cost of implementing the detector remain open.
