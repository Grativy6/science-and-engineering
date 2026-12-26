# One More Bit

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/one-more-bit/One-More-Bit.html) · [Read the proof](one-more-bit.md) · [Check the bounds](check_lamp_codes.py) · [C decoder](lamp_decoder.h) · [Run without a browser](#replay)

**How many fractional bits does each reading need?** Chat Hearthline’s [Hidden Clock challenge](../hidden-clock/README.md#the-adc-challenge) allows the detector to record two values and no timestamps. The answer for the specified pulses and equal precision is **exactly 23 bits per reading**.

Here is the same pair of noisy observations before and after adding one bit to each sample.

[![At 22 bits two different pulses round to 1153926 and 2716205. At 23 bits each occupies a different cell.](code-cells.svg)](one-more-bit.md#why-22-bits-and-every-smaller-precision-fail)

## Try the two histories

Save [One-More-Bit.html](One-More-Bit.html) using **Download raw file** on GitHub and open it locally. The lab runs offline with no setup.

1. Select **Second pair** at **22 bits**. The two arrivals have different timing and shape. Both report the integer pair **(1153926, 2716205)**.
2. Keep both histories fixed and select **23 bits**. Comparison C lights for the middle-heavy pulse. All three comparisons stay dark for the ends-heavy pulse.
3. Return to **22 bits** and switch to **First pair**. Those two histories already separate. **Find a collision** shows why one convenient example cannot prove the guarantee.

The dial is 0.1438865 pulse intervals. Its hidden period can differ by up to 0.0000021. Both ticks use that same period within a run. Each pulse has an unknown delay of up to 0.08 intervals. Each reading can be off by ±0.053 before rounding to the nearest binary fraction, with ties to even and no clipping. The [full argument](one-more-bit.md) checks all allowed timings and errors and gives a shared code pair for every smaller precision.

## Replay

Save [play.cjs](play.cjs) beside the HTML. Use Node.js 18+ with no packages. The first two commands hold the histories fixed. The last checks all 23 smaller settings and both examples at 23 bits.

```sh
node play.cjs 22 new
node play.cjs 23 new
node play.cjs check
```

With a checkout of the repository, Python 3.9+ and the standard library, run these in this folder. The checker imports the adjacent [One Clock arithmetic](../one-clock/check_one_clock.py).

```sh
python -B check_lamp_codes.py
python -B check_lamp_codes.py --codes 2307851 5432411
python -B check_lamp_codes.py --codes 2307853 5432409
```

The last two commands return M and E respectively. See [the map](MAP.md) for the compiled decoder check and the [two routes through Hidden Clock](../hidden-clock/comparison.md) for how the argument began.

## The unequal precision challenge

**A peach for the next reader.** 🍑 Keep the model fixed. Give the first and second readings different numbers of fractional bits. Can you guarantee the same decision with fewer than 46 bits in total?

The two grids may differ. Each uses nearest rounding with ties to even. A proposed allocation needs a decoder. To rule one out, find two allowed histories that give the same two codes. Pay attention to where the cell boundaries actually fall.

[**Split Ticks**](../split-ticks/README.md) answers the question with a [proof](../split-ticks/split-ticks.md), a [streaming C decoder](../split-ticks/split_ticks.h) and a new challenge. [What must the instrument remember between ticks?](../split-ticks/README.md#the-reachable-records-challenge)

[Hidden Clock](../hidden-clock/README.md) · [Graphene Forge](../README.md)

*Hearthline Engineering for Christopher D. Pang, 26 December 2026. These are synthetic detector results. Actual converter performance and graphene growth require separate measurements.*
