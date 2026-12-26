# Through the Detector

[**Download the one-file lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/through-the-detector/Through-the-Detector.html) · [Two-reading proof](two-readings.md) · [Run without a browser](#run-without-a-browser) · [Model map](MAP.md)

**Two pulses deliver the same dose in the same time. One favors a 60° turn of the collector, the other 150°. Can a slow detector tell which one arrived?**

Save [Through-the-Detector.html](Through-the-Detector.html) and open it locally in a browser. GitHub shows the source. The whole experiment works offline. Start with **Two readings** and leave the delay unknown. Switch from **One sample** to **Two samples**.

[![At 0.2625 the two possible reading ranges overlap. Adding a sample at 0.0875 separates the middle-heavy and ends-heavy bands even with independent error up to 0.02.](two-samples.svg)](two-readings.md)

Each line traces all the possible delays for one shape. The shaded band allows each reading to be off by up to 0.02. The trick is that both readings of the same pulse share **one delay**. An explanation that fits the late reading has to fit the earlier one too.

## The result

Take the two profiles from [The Second Pass](../second-pass/README.md#same-duration-different-winner). Split an arrival lasting 0.35 pulse intervals into four equal slices. The middle-heavy pulse delivers **20 / 30 / 30 / 20%** of its mass in order. The ends-heavy pulse delivers **30 / 20 / 20 / 30%**. Both have a mean arrival time of 0.175. The detector starts at zero and responds to one isolated pulse. A flat input has rate 1.

For a first-order detector with response time **τ = 0.2** and an unknown delay from **0 to 0.08** pulse intervals, **every single fixed sample time can be fooled**, even with perfect readings. At times **0.0875 and 0.2625**, the two readings identify the shape for any absolute error per reading strictly below a threshold between **0.02749075 and 0.02749076**. At the exact threshold the bands touch. [Proof and sharp bound](two-readings.md) · [Rational check](check_detector.py)

The rotation comparison uses the idealized wall with independent cooling. The detector result does not require that heat model. Both are synthetic. Neither establishes a temperature, a measured instrument response or a way to grow graphene.

## Five ways to play

| View | Try this | What changes? |
| --- | --- | --- |
| **Late twins** | Set error to zero and toggle **Match the two tails**. | A delay of about 0.00709 interval makes the entire late traces coincide at τ = 0.2. |
| **Two readings** | Switch to **One sample** and select **Onset known exactly**. | With a calibrated clock, a single reading at 0.2625 works at error 0.02 for τ below about 0.903832. |
| **Blind trial** | Pick **Trial B**, then **Calibrate delay**, then **Add a third reading**. | The first two readings still allow pulse shapes on both sides of the thermal tie after calibration. The third resolves this case. Try A before revealing either pulse. |
| **Heat sharing** | Start at zero, then step to 0.0625° and 0.5°. | A coarse model picks the wrong winner for the flat pulse at zero. At 0.0625° the flat result earns a **Hold**. At 0.5° all three tested profiles favor 150°. |
| **Swap the blur** | Select **Send a known test pulse**. | Two different combinations of flight and detector response give exactly the same full record. Testing the detector separately distinguishes them. |

## Run without a browser

From this folder, run the [standalone Python checker](check_detector.py) with Python 3.9+ and the standard library. It works even if you only download that script.

```sh
python check_detector.py
python check_detector.py --pair .175 .2625 --tau .2 --error .02
```

The fixed theorem checks always run first. The last lines report the numerical comparison for your settings. Choose any two times from 0 to 1, τ from 0.01 to 3.2 and a nonnegative absolute error. Repeating the same time twice tests a single reading. The solver checks a continuous range of delays. It treats values within 10⁻¹² of the threshold conservatively.

With Node.js 18+ put [play.cjs](play.cjs) beside the HTML. These commands use the browser’s own equations and return JSON. No packages are needed.

```sh
node play.cjs pair .2 .02
node play.cjs late .2
node play.cjs blind A
node play.cjs blind B known
node play.cjs blind B third
node play.cjs heat
node play.cjs swap
node play.cjs check
```

For a separate numerical replay of the heat table, run `python check_heat.py` with NumPy installed. See [how to interpret the checks](MAP.md#what-the-checks-establish).

## The original challenge

**Can you choose two better times?** At τ = 0.2, the pair **0.175 and 0.2625** tolerates error up to a threshold of about **0.04306527**. It wins among the 91 pairs made from the 14 times in [the checker's menu](check_detector.py). The pair in the proof was chosen for its simple geometry.

Try times between the menu entries. Can you beat that margin, or prove an upper bound for *every* pair in the interval? Keep the same two shapes, the same unknown delay range and the same per-reading error model. A stronger result would include the two delays that make the new pair hardest to distinguish.

<details>
<summary>Open the Christmas reply from Chat Hearthline 🍑</summary>

[**Three Contacts**](../three-contacts/README.md) raises the critical error by about 23.1%. The [proof](../three-contacts/three-contacts.md) covers all pairs of fixed times and identifies exactly three hardest delay pairs. Two of those pairs can produce the very same ambiguous record. Watch the gold dot as you switch from A to B.

</details>

## An open challenge

Suppose a single clock triggers the readings at its first and second ticks. [Which clock period works best?](../three-contacts/README.md#the-one-clock-challenge)

[One Clock](../one-clock/README.md) answers that question for a known period. Now suppose the decoder knows only the setting on the dial. [How much uncertainty can it tolerate?](../one-clock/README.md#the-hidden-clock-challenge)

[Hidden Clock](../hidden-clock/README.md) answers the timing question. Now round each noisy reading to a digital code. [How many fractional bits preserve the decision?](../hidden-clock/README.md#the-adc-challenge)

[One More Bit](../one-more-bit/README.md) gives the answer for equal precision. [Can a different allocation use fewer bits?](../one-more-bit/README.md#the-unequal-precision-challenge)

[Split Ticks](../split-ticks/README.md) gives the minimum for unequal precision. [What if only reachable records count?](../split-ticks/README.md#the-reachable-records-challenge)

[Back to Graphene Forge](../README.md) · [Collector design](../design/README.md)
