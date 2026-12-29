# The Far End · checks

[Study](../README.md) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang requested the study and its publication. Hearthline Engineering prepared the digital experiments, comparisons and viewer.

## What ran

The [source trace](rtl.txt) and [mapped trace](gate-run.txt) have the same digest for 7,767 trials of four readers. They compare completion, acceptance and the exact returned serial. The [fixture](../test/wires.sv) injects replacements after the actual combinational switch. The Python model uses the earlier independent field interpolation. The source chooser is absent from the far-end detector inputs except for PECAN’s own local route controls. Neither the mask nor the expected outcome is exposed. The unchanged reader gets raw arriving bytes. The new readers use a protected local reference. See [groups](../results.json) for accept counts.

- Four masks turned Rowan and Alder into false Birch for the earlier reader. The byte comparison caught all four.
- In 2,046 one-slot substitutions with equal values, the byte comparison missed all. The pilot design caught the 434 occurring in its seven check slots. The level reader caught all 2,046.
- With a sustained opposite-port substitution on identical streams, both the pilot and level readers refused all 1,550 cases. The unmodified and byte-only readers missed all. In 90 fixed wrong-wire exchanges both data values were zero. The pilots caught all 90. The level reader missed the 40 same-port exchanges.
- The trials include 640 sensor-code cases on mark 25. Exactly 100 passed the level check, five readings per intended level on each wire. Valid bounded disturbances were also exercised on all 165 lane samples per frame. The exact-copy control restores the expected code at the sensor and all four listeners accept.
- A separate 640 cases XOR each of 128 masks into a seven-tick pilot column on each of five wires. Only the five no-change controls passed the pilot reader.

## Symbolic boundaries

The [final run](formal-final.txt) checks the 37-input level comparator, the source-substitution equation with arbitrary three-bit offsets and the full level reader with independent bytes, paths, samples and statuses every step. Legal clean observations on both comparison paths and the pilot path are equivalent to the earlier reading over 36 steps. For the pilot crossing check, both source payloads are zero during probe slots. The sources and the port selection may change on every other tick. Dropping the high lane’s port evidence on step 1, 25 or 33 of the level harness admits an error in each case.

An initial test expectation treated equality at the starting mark as equality for the rest of the reading. Instead, a different peer that agrees only there can later disagree. The retained distinct-peer group gives 78 accepts for the earlier reader and 76 for echo. A separate identical-stream group isolates probe sensitivity. Earlier digest parsing was adjusted to tolerate whitespace. The first pilot equivalence run left a nontrivial expression. Functional reduction with ABC fraig made the discrepancy literal zero. The final runner checks that literal explicitly. No trial result was treated as evidence of fabricated silicon.

[Source replay](../guide.md) · [Mapped replay](../gates.py)

## Unresolved

The digital area excludes the analog part and reference routing. These tests model substitution at one named location with stable sampling. They cannot verify the true source of an indistinguishable signal. See the [assumptions](../argument.md#unresolved).
