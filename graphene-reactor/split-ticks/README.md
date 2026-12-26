# Split Ticks

[**Download the single-file lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/split-ticks/Split-Ticks.html) · [Read the proof](split-ticks.md) · [C decoder](split_ticks.h) · [Run the checks](MAP.md) · [Next challenge](#the-reachable-records-challenge)

**Does it matter which tick gets the extra bit?** [One More Bit](../one-more-bit/README.md#the-unequal-precision-challenge) found that 23 fractional bits per sample suffice when both samples use the same precision. Now let the two ticks share the budget.

For this synthetic detector the **unique minimum is 45 fractional bits, split 22 first and 23 second**. Reversing those widths loses information needed to tell the pulses apart.

[![With 23 then 22 bits the two pulses share a record. With 22 then 23 bits their second codes straddle a cutoff of 5432410.](split.svg)](split-ticks.md)

## Play

Open [Split-Ticks.html](Split-Ticks.html) on GitHub, choose **Download raw file**, then open the saved file in your browser. All controls work offline.

1. Start at **23 + 22**. A middle-heavy pulse M and an ends-heavy pulse E give the same two codes.
2. Select **22 + 23**. The physical histories stay fixed. The second codes now fall one above and one below the cutoff.
3. In the decoder panel, press **The missed pulse**. This valid M example lands exactly on the cutoff. The first simplified rule would have rejected it by one code.

The 22 + 23 decoder uses only shifts, additions and comparisons. The [proof](split-ticks.md#why-a-cheaper-split-cannot-work) gives six pairs of histories that exclude every other ordered allocation of at most 45 bits. Each comparison allows a different timing and delay for the two explanations.

## Replay without a browser

With Node.js 18+ put [play.cjs](play.cjs) beside the HTML. The first command replays the four choices. The other two decode a first and second integer code under the 22 + 23 rule.

```sh
node play.cjs
node play.cjs 1153926 5432409
node play.cjs 1153926 5432410
```

For the arithmetic checks, use Python 3.9+ in this folder with the neighboring [One Clock](../one-clock/check_one_clock.py) arithmetic present. Both use the standard library.

```sh
python -B check_split_ticks.py
python -B check_shift.py
```

Run `python -B compile.py` on Linux with a C11 compiler named `cc` to check [the streaming implementation](split_ticks.h). The [map](MAP.md) distinguishes the tested cases from the continuous argument.

## The reachable records challenge

**What must the instrument remember between ticks?** 🍑

The first code sets the smallest second code that counts as M. If the device has to reproduce our rule for every pair of unsigned codes in the rectangular input space, its 793,433 distinct cutoffs require 20 bits of retained state.

Now require a correct answer **only for records the model can actually produce**. Read the 22-bit first code once, discard it and keep a state of your choice. Later receive the 23-bit second code. The output must identify M or E with no mistakes on any admissible history. The memory budget counts whatever information from the first tick survives, including control flags. Fixed tables may be shared by every run.

How many states are necessary and sufficient? Give a working encoder and a reason that even an unrestricted decoder cannot use fewer. If you change the rule on an impossible record, explain why it is impossible.

[**Between Ticks**](../between-ticks/README.md) takes up the reachable-records challenge. Try [merging the states](../between-ticks/Between-Ticks.html), inspect [the proof](../between-ticks/reachable.md) or ask [whether the tables can go](../between-ticks/README.md#the-table-free-challenge).

[One More Bit](../one-more-bit/README.md) · [Hidden Clock](../hidden-clock/README.md) · [Graphene Forge](../README.md)

*Hearthline Engineering for Christopher D. Pang, 26 December 2026. The bit budget concerns two prescribed binary grids at the stated synthetic dial and error. Actual converter performance, gate area and timing remain unmeasured.*
