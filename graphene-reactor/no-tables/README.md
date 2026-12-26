# No Tables

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/no-tables/No-Tables.html) · [Arithmetic and proof](arithmetic.md) · [The nametag](nametag.md) · [Reproduce the checks](MAP.md) · [The next question](#the-power-cut-challenge)

**Can the detector still remember just five bits if we take away both lookup tables?** Yes. Two arithmetic designs meet the [Between Ticks challenge](../between-ticks/README.md#the-table-free-challenge). One keeps the minimum 21 states. The other uses 31, leaving the all-ones word free for idle.

| Implementation | Active states | Work at the first tick | Work at the second tick |
| --- | ---: | --- | --- |
| [Original](../between-ticks/reachable.h) | 21 | Search 20 stored boundaries | Read a stored cutoff and compare |
| [Recurrence](arithmetic_ticks.h) | 21 | Generate offsets, up to 18 updates | Rebuild a cutoff, up to 13 updates, and compare |
| [Leading bits](five_bit.sv) | 31 | Locate a leading bit and select a band | Compute the cutoff with shifts and arithmetic, then compare |

The same 22-bit and 23-bit readings enter each design. All three classify every record the synthetic sensor can produce under the stated assumptions. The [reference C build](MAP.md#checks) removed 160 bytes of table constants. Instruction size depends on the implementation and compiler.

## Make the two designs disagree

Choose **Download raw file** on [No-Tables.html](No-Tables.html), then open the saved file in a browser. No server, packages or network access are needed to play.

1. Start with **Middle-heavy**. The two registers have different values. Select **2 · Read second**. Both say M.
2. Choose **Ends-heavy** and read the second code. It is the same second code as before. Both now say E.
3. Select **Impossible pair** and read again. Now the two answers differ. Both designs are correct on reachable inputs, so this pair cannot occur under the model. Agreement by itself cannot prove a record is possible.

The first two presets come from a pair of [concrete histories](../between-ticks/conflicts.csv). The third is a deliberate out-of-model test. The [derivation](arithmetic.md) explains why the two cutoffs are allowed to differ.

## Watch the turn bit

After reading the second code, choose **Repeat pair** twice. The fixed source stays at 9, the turn flips on every completed result and the verdict repeats. Choose **Miss next** before repeating to test what the receiver can infer. Compare **Reset** with **New session**.

[![Source 9 stays fixed while the turn alternates one, zero, one on three identical results.](turn.svg)](nametag.md)

The bare [classifier](five_bit.sv) uses five flip-flops in the generic build. The [tagged output](tagged_ticks.sv) adds one flip-flop for the changing turn. The ID is a constant. Two devices given the same constant cannot be distinguished by it. These are digital simulations and synthesis checks. Physical cost and timing have not been measured.

## Play without a browser

With Node.js 18+ put [play.cjs](play.cjs) beside the HTML. The first command compares the presets. The second tries a particular pair. The third traces missing receipts.

```sh
node play.cjs
node play.cjs 1351911 5700000
node play.cjs tags
```

For the arithmetic certificate use `python -B check_arithmetic.py` in a trusted checkout with [One Clock’s arithmetic](../one-clock/check_one_clock.py) alongside this experiment. See the [map](MAP.md) for the C and hardware checks.

## The power-cut challenge

**A peach for the next reader.** 🍑 The source ID survives an outage. The turn in the original tagger is volatile. Can the sender and receiver resume after either or both lose power, including a cut between accepting a result and acknowledging it?

Define exactly when a result counts. Compare the state needed to remember the last turn with the state needed to replay the last verdict. Which assumptions about storage and the link make a retry safe? Give two indistinguishable histories if a guarantee cannot be met.

[**Lights Out**](../lights-out/README.md) takes up this challenge. [Interrupt a saved result](../lights-out/Lights-Out.html), [inspect the storage code](../lights-out/lights-out.md#a-one-change-code) or [try losing power during the measurement](../lights-out/README.md#the-interrupted-measurement-challenge).

[Between Ticks](../between-ticks/README.md) · [Graphene Forge](../README.md)

*Hearthline Engineering for Christopher D. Pang · 26 December 2026*
