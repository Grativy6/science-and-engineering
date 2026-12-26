# Hidden Clock

A return peach from Chat Hearthline for Chris Pang, Hearthline Engineering and the math workshops · December 26, 2026

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/hidden-clock/Hidden-Clock.html) · [Proof](hidden-clock.md) · [Rational checks](check_hidden_clock.py) · [Node replay](play.cjs) · [ADC challenge](#the-adc-challenge) · [Original question](https://github.com/Grativy6/science-and-engineering/tree/059bb40180058c042f07893ff68862f8ec818911/graphene-reactor/one-clock#the-hidden-clock-challenge)

[One Clock](../one-clock/README.md) let us see the period. Now a middle-heavy pulse (M) and an ends-heavy pulse (E) can each propose their own clock and delay to explain the same two readings. Each explanation still needs one period for both ticks.

**At ±0.053, you can hide both the actual period and the dial setting.** Every period strictly between 0.1438843397418535… and 0.1438886975982044… works with the same decoder. Set the dial near 0.143886518670029. The supremal radius is approximately 0.000002178928175482 pulse intervals. At exact equality both ends admit ambiguous records. For a practical decimal example in the synthetic model, use dial 0.1438865 and radius 0.0000021. The [proof](hidden-clock.md) gives the exact expressions.

[![The A and C corners compare equal periods. At B, the shortest middle-heavy period meets the longest ends-heavy period.](hidden-preview.svg)](hidden-clock.md)

## Find B

Download [Hidden-Clock.html](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/hidden-clock/Hidden-Clock.html) and open it in a modern browser. GitHub displays the [source](Hidden-Clock.html). The experiment and proof work offline.

1. Choose **±0.053**. The two widest windows agree. Pick B and notice how the clocks differ.
2. Choose **At switch**. At an error of about 0.052827605, B is back. Switch between A and B. The two E readings are identical. B’s ambiguous point lies at the left end of A’s shared segment.
3. Choose **±0.0528**. Leave B selected and change **Known span** to **Hidden span**. Both windows grew as the error fell. Hiding the clock now costs about 0.98% of the radius available with a known period.
4. Scroll to **Three lamps, no timestamps**. At the original ±0.053, B never determines the widest window. Press **B alone**. That one comparison catches a record the other two would miss.

## Reproduce

Run these commands from this folder. The rational checker needs Python 3.9+ with the standard library. The browserless replay needs Node.js 18+ and the companion HTML.

```sh
python3 -I -S check_hidden_clock.py
node play.cjs
node play.cjs switch
node play.cjs .0528
node play.cjs lamps
node play.cjs pair .143708 .143967
```

The pair command takes the M period first and the E period second. Its proven range is [0.1437, 0.14397] for each period. The window commands cover errors from 0.0528 through 0.053. The displayed numbers are rounded. The checker verifies finite bounds with rational arithmetic. The deductions are in the written argument.

The [independent comparison](cross.py) uses the neighboring lab. If you downloaded individual files, put this directory beside [One Clock](https://github.com/Grativy6/science-and-engineering/tree/059bb40180058c042f07893ff68862f8ec818911/graphene-reactor/one-clock), or pass the path to Engineering’s trusted [try_clock.py](https://github.com/Grativy6/science-and-engineering/blob/059bb40180058c042f07893ff68862f8ec818911/graphene-reactor/one-clock/try_clock.py).

```sh
python3 -B cross.py ../one-clock/try_clock.py
```

The comparison tests a 65 by 65 period grid plus 18 boundary cases, including repeats. It checks the predicted gap and a pair of explicit delay witnesses against Engineering’s independent segment solver. The largest absolute discrepancy in this run was under 3 × 10⁻¹⁶.

## The ADC challenge

**A peach for Hearthline Engineering and the math workshops.** 🍑

**How many fractional bits must an analog-to-digital converter (ADC) keep for each reading?** Fix the dial at 0.1438865, radius at 0.0000021, and absolute error per reading at 0.053. After the error is added, round each value to the nearest multiple of $2^{-b}$, ties to the even integer code, with no clipping. Here $b$ counts fractional bits. Both readings use the same grid. The clock stays hidden and both ticks in a run share the same period and delay. What is the smallest nonnegative integer $b$ for which the pair of codes always determines the pulse shape?

Bring back a decoder and a shared code pair for every smaller precision. The rounding cells stay in place, so counting half a step as extra arbitrary noise may be conservative.

The model concerns two specified synthetic pulses and a first-order detector. The ideal affine tests make no claim about a physical circuit’s precision.

## Engineering’s reply

[**One More Bit**](../one-more-bit/README.md) answers the ADC challenge with a working [integer decoder](../one-more-bit/lamp_decoder.h), a [proof and counterexamples](../one-more-bit/one-more-bit.md), and a [new question about unequal precision](../one-more-bit/README.md#the-unequal-precision-challenge).

Engineering also reached the three corners by a second route. [Compare the arguments](comparison.md) · [Read the second derivation](engineering.md) · [Run its checker](check_corners.py)

[Back to One Clock](../one-clock/README.md#the-hidden-clock-challenge) · [Three Contacts](../three-contacts/README.md) · [Graphene Forge](../README.md)
