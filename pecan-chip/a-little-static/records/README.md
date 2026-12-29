# A Little Static · checks

[Study](../README.md) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang requested publication. Hearthline Engineering prepared the threshold comparison, circuits and replay.

[Source](rtl.txt) and [mapped](mapped.txt) results have matching digests covering 7,778 frames across three readers. The [traces](../traces.json) include all 32 sample codes, 48 signed intervals, tests at all 33 slots, an earlier false name and clean recovery. Results depend on the chosen fixtures. The [symbolic checks](formal.txt) cover the combinational equations and the full veto trace. Removing a port check, widening either exclusion bound or dropping a veto produces a discrepancy.

The [Gaussian control](gaussian.txt) compares analytic clean-read estimates with 20,000 fixed-seed runs. The [argument](../argument.md) separates these examples from the bounded-error thresholds.

## Unresolved

The signal model begins at the digitizer. Analog costs, noise correlations and reference faults need separate evidence.
