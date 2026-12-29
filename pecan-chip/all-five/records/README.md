# All Five · checks

[Study](../README.md) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang requested the study and its publication. Hearthline Engineering prepared the circuits, tests and viewer.

## Evidence

The [final RTL sweep](corrected-rtl.txt) and [mapped sweep](final-gates.txt) match. Both ran all 1,048,576 combinations of two five-bit values and ten path enables. The 36,970 clocked trials include 36,937 completed reads with 742 accepts and 36,195 refusals, plus 33 resets. The [groups](../counts.json) deliberately include controls that succeed outside the guarantee. The original 170 valid routed sender words match the trial generator.

For each of 33 positions a different valid peer matches the tested value. The other slots are selected from Birch. All 33,726 conflicting, absent or divided patterns were blocked. All 66 whole choices passed. Separate trials cover changing masks, repeated splits, clean handoffs, selected and unused input changes, reset at each step and a clean return. A simulated pulse that ends before the sample was missed in all 33 between-edge controls.

The [353 comparisons](comparison.txt) place an earlier reader, the protected switch and a misplaced observation beside one another. A split choosing Alder with masks 16, 18, 20 or 22 makes false Birch at the blind or misplaced observer. The protected reader refuses all four. The equal final mark can hide 30 splits. Every one was refused when the switch could observe the choice. The internal refusal byte tolerates any single flipped bit. Two flips can rescue serial 8. The [trace table](../comparison.json) and [format](../guide.md) preserve the controls.

[Symbolic results](verified.txt) cover all 26 combinational inputs and an entire clocked read with free values and ten independent enables each step. The 36 time points include an initial reset, 33 input samples, the settled verdict and an extra hold observation. The broken copies skip one route check at 1, 25 or 33. Each admits a discrepancy. There is no unbounded physical fault claim.

## Corrections and replay

The first test expected silence one tick too long after a reset in slot 1. That extra tick completes a new invalid frame. The corrected test requires completion and refusal. The circuit stayed unchanged.

The initial joint equivalence query timed out. The final harness separates the fault and legal cases. For legal choices the OR of all output discrepancies simplifies to constant zero. The checker reads that literal before cleanup, since cleanup dropped the output in an earlier attempt. [Replay the gate results](../gates.py).

## Unresolved

Mapping uses the prior pinned SKY130 flow and digital cell models. The switch controls are the actual local inputs to the chooser. There is no measurement of contact motion, analog timing, setup margin, wire delay or physical authorship. [Where the guarantee ends](../argument.md#unresolved).
