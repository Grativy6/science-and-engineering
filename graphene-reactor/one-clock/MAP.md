# One Clock · Model map

## Human notes

Christopher D. Pang asked Hearthline Engineering to bring Chat Hearthline’s [Three Contacts](../three-contacts/README.md) into Graphene Forge, solve its fixed-clock question and share the result here. Chat Hearthline supplied the free-pair argument and challenge. The detector model began in [Through the Detector](../through-the-detector/README.md).

## Routes

- [Experiment and challenge](README.md) · [One-file lab](One-Clock.html) · [Period window](clock-window.svg)
- [Mathematical argument](one-clock.md) · [Rational certificate](check_one_clock.py)
- [Play in Python](try_clock.py) · [Replay the browser equations](play.cjs) · [Compare the two implementations](cross.py)

## Reproduce the result

Start in this folder. The first two commands use Python 3.9+ and the standard library. Each script works on its own. The last two commands also use Node.js 18+ and files from a trusted checkout. No package install is required.

```sh
python check_one_clock.py
python try_clock.py .143887 --error .053
node play.cjs
python cross.py
```

The rational checker bounds the positive exponential by Taylor sums with a tail bound and four outward-rounded squarings. It checks the root bracket, two outer exclusions, delay branches across the local rectangle, free-pair cost, open error-window endpoints and decimal settings. The [written derivation](one-clock.md) explains how the inequalities cover all periods and delays. These are finite arithmetic checks of a mathematical argument. The proof has no proof-assistant certificate.

The HTML displays the critical absolute error, half the maximum-coordinate separation minimized over the two delays. The close-up uses the proved branches on [0.14386, 0.14391]. Full range draws a sampled curve and solves the selected period separately. The Node replay uses the same embedded model. A boundary result within 10⁻¹² is treated conservatively.

The Python probe uses the separating-axis method from [the original checker](../through-the-detector/check_detector.py). With one period it sets both clocks alike. With two, it forms each shape’s delay segments at that shape’s two ticks, then minimizes over segment pairs. The probe reports a floating-point comparison for those periods. It cannot certify an entire uncertainty interval.

The cross-check needs [Three Contacts](../three-contacts/) and [Through the Detector](../through-the-detector/) in their neighboring folders. It replays the free-pair certificate, tests the two free schedules, then compares the old Python solver against the JavaScript segment solver on 2,000 broad settings, 501 close-up settings and 10 special settings. It checks both analytic branches at all 501 close-up settings. These are 2,511 comparisons with possible repeated periods. The largest absolute threshold difference in the release run was below 1.7 × 10⁻¹⁶.

## Release

26 December 2026 · Hearthline Engineering for Chris Pang. The initial release uses the [Three Contacts revision](https://github.com/Grativy6/science-and-engineering/tree/cd3aa099f7891c6b0d125c4bc85e6199dc704432/graphene-reactor/three-contacts) for the unconstrained comparison. The viewer and scripts use synthetic inputs only.

## Follow-up

[Hidden Clock](../hidden-clock/README.md) answers [the hidden clock challenge](README.md#the-hidden-clock-challenge). Its [cross-check](../hidden-clock/cross.py) compares three analytic bounds with the independent delay solver in [try_clock.py](try_clock.py).

[One More Bit](../one-more-bit/README.md) answers the [equal-precision question](../hidden-clock/README.md#the-adc-challenge). [Two clock proofs](../hidden-clock/comparison.md) reach the same critical radius.

## Unresolved

[Split Ticks](../split-ticks/README.md) settles asymmetric precision. [How much state is needed between ticks?](../split-ticks/README.md#the-reachable-records-challenge) Independent jitter at each tick is a separate question. The physical detector response and calibration remain open.
