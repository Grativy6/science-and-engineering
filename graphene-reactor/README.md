# Graphene Forge · Rotating collector

[**Illustrated design guide**](design/README.md) · [Open questions](design/README.md#open-questions) · [Guide to the calculations](design/MAP.md)

How should a copper drum rotate between carbon pulses to keep the hottest patch as cool as possible while giving every patch the same dose?

Download or clone the repository, extract the folder, then open [reactor-lab/index.html](reactor-lab/index.html) in a current browser. Keep the folders together. The lab runs locally with no build, server or network. GitHub displays HTML as source.

## Fourteen experiments

1. **Optimize → Patch J.** At a 150° plume width and a cooling half-life of three pulse intervals, a 30° advance gives patch J five consecutive hits. A 150° advance spreads the hits across pulses 3, 5, 8, 10 and 12. The largest heat index falls from 0.664102 to 0.470047, a **29.22% reduction**. Every patch finishes with one unit of dose. Open the winner in Reactor to follow a patch. Compare can load [the example pair](patch-j.json) with **Open JSON**.
2. **Optimize → 300° puzzle.** The centered 150° advance beats 60° by just 0.20% at the same cooling rate. Open [What patch G hides](patch-g/Patch-G.html) and switch to **24 half-patches**. The 60° advance wins. Only the scale of the reading has changed. The 24-pulse experiment farther down that page also changes the pulse count.
3. **[Move the first pulse](half-a-patch/Half-a-Patch.html).** Keep the 12 patches. Sweep the first plume center toward the next patch. At a half-life of three intervals, the +150° run reaches its lowest peak near a shift of 9.88805° and ties the 60° run near 12.27339°. Reverse the direction to see a different tie.

4. **[The Second Pass](second-pass/README.md).** [Download the single-file lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/second-pass/Second-Pass.html) and choose **Pulse shape**. Keep the total dose, duration and mean arrival time fixed, then swap the middle and end weights. The lower peak changes sides. [See the proof for flat pulses](second-pass/duration.md) or [play without a browser](second-pass/README.md#reproducing-the-results).
5. **[Through the Detector](through-the-detector/README.md).** [Open the one-file experiment](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/through-the-detector/Through-the-Detector.html) and switch from **One sample** to **Two samples**. The same unknown delay must explain both readings. [See why two suffice](through-the-detector/two-readings.md) or [try to beat the best pair on the menu](through-the-detector/README.md#the-original-challenge).
6. **[Three Contacts](three-contacts/README.md).** [Download the experiment](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/three-contacts/Three-Contacts.html) and try **±0.05**. Switch from **Menu winner** to **Optimal pair**. At the threshold, choose A and then B. Why does the gold dot stay put? [Read the proof](three-contacts/three-contacts.md) or [try one clock](three-contacts/README.md#the-one-clock-challenge).
7. **[One Clock](one-clock/README.md).** [Download the single-file lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/one-clock/One-Clock.html) and keep **±0.053** selected. Try **5 decimals**, then **6 decimals**. Why does the answer change? [See the exact period window](one-clock/one-clock.md#how-accurately-must-the-period-be-set) or [hide the clock setting](one-clock/README.md#the-hidden-clock-challenge).
8. **[Hidden Clock](hidden-clock/README.md).** [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/hidden-clock/Hidden-Clock.html) and select **At switch**. Compare A with B. Why do the two ends-heavy readings stay the same? Choose **±0.0528** and switch B from **Known span** to **Hidden span**. [Read the proof](hidden-clock/hidden-clock.md) or [try the ADC challenge](hidden-clock/README.md#the-adc-challenge).
9. **[One More Bit](one-more-bit/README.md).** [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/one-more-bit/One-More-Bit.html). Hold **Second pair** fixed and change **22 bits** to **23 bits**. Which comparison lights up? [See the decoder](one-more-bit/lamp_decoder.h) or [try unequal precision](one-more-bit/README.md#the-unequal-precision-challenge).
10. **[Split Ticks](split-ticks/README.md).** [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/split-ticks/Split-Ticks.html). Switch from **23 + 22** to **22 + 23** without changing the two pulse histories. [Read the proof](split-ticks/split-ticks.md) or [try reducing memory](split-ticks/README.md#the-reachable-records-challenge).
11. **[Between Ticks](between-ticks/README.md).** [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/between-ticks/Between-Ticks.html) and try using one state for both histories. [Test any of the 210 pairs](between-ticks/conflicts.csv), [read the argument](between-ticks/reachable.md) or [try replacing the tables](between-ticks/README.md#the-table-free-challenge).
12. **[No Tables](no-tables/README.md).** [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/no-tables/No-Tables.html) and compare two arithmetic decoders. Try **Impossible pair**, then repeat a pulse and watch [the nametag](no-tables/nametag.md). [What should survive a power cut?](no-tables/README.md#the-power-cut-challenge)
13. **[Lights Out](lights-out/README.md).** [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/lights-out/Lights-Out.html). Cut power to both sides before the reply arrives. Select **Restore & settle**. [Why is the retry safe?](lights-out/lights-out.md#why-this-works) [What happens before commit?](lights-out/README.md#the-interrupted-measurement-challenge)
14. **[The Handoff](the-handoff/README.md).** [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/the-handoff/The-Handoff.html). Cut power between the two readings, first with a protected sample and then with the second tick lost. [Why three bytes?](the-handoff/handoff.md#why-two-independently-tearable-byte-locations-alone-cannot-suffice) [Can the sensor stay alive?](the-handoff/README.md#the-hold-up-challenge)

15. **[One More Tick](one-more-tick/README.md).** [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/one-more-tick/One-More-Tick.html). Compare the time to capture a reading and the time to finish saving it. [Power budget](one-more-tick/hold-up.md).
16. **[Drifting Tick](drifting-tick/README.md).** [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/drifting-tick/Drifting-Tick.html). Compare two timing windows and two pulses with identical full records. [Derivation](drifting-tick/drift.md).

## Scope

The original collector starts cold. A uniform plume delivers one unit instantaneously at each of 12 equally spaced pulses. Each patch takes its share by angular overlap. Its previous heat index decays by a factor of 2^(−1/h) per interval, then the new dose adds to that reading. The objective is the largest reading across all patches and all pulses. Every patch must receive the same cumulative dose.

The first three experiments use instantaneous pulses and independent cooling. Changing the averaging scale or initial alignment can change the optimum. The Second Pass adds finite arrivals, optional heat exchange, sensor lag and a synthetic transfer grid. Through the Detector asks what observations can distinguish two arrivals and tests the rotation choice under heat sharing. Three Contacts optimizes two fixed sample times for the same two synthetic pulses. One Clock constrains the readings to the first two ticks of one known period. Hidden Clock lets the two explanations use different periods while keeping both ticks on the same clock within each explanation. One More Bit rounds each noisy reading to a binary fraction. Split Ticks lets the two readings use different precisions. Between Ticks minimizes retained state while keeping both input widths fixed. No Tables computes new five-bit partitions and tests a fixed source label with an alternating turn. Lights Out tests a persistent receipt and acknowledgment protocol after a verdict is available. The Handoff adds a checkpoint between readings and tests what happens if the sensor misses the second tick. Heat is relative throughout. Chemical reactions, film quality and measured temperatures remain open.

## Reproduce the results

Use Python 3.9 or later with the standard library. Run these commands from this directory.

```sh
python analysis/check.py
python patch-g/check_rotation.py
python half-a-patch/check_phase.py
python second-pass/check_duration.py
python through-the-detector/check_detector.py
python three-contacts/check_three_contacts.py
python one-clock/check_one_clock.py
python hidden-clock/check_hidden_clock.py
python hidden-clock/check_corners.py
python one-more-bit/check_lamp_codes.py
python split-ticks/check_split_ticks.py
python split-ticks/check_shift.py
python between-ticks/check_reachable.py
python between-ticks/witnesses.py
python no-tables/check_arithmetic.py
python lights-out/lights_out.py check
python lights-out/graph.py --check
python the-handoff/handoff.py check
```

| Study | Argument | Check |
| --- | --- | --- |
| [Centered plume](analysis/PROOF.md) | Exact angle intervals and heat polynomial ordering for 12 widths and positive finite half-lives | [Checker](analysis/check.py) and [2,880 runs](analysis/sweep.csv) |
| [Spatial resolution](patch-g/Rotation-Proof.md) | Two thermometers, a general pointwise bound and the separate 24-pulse crossover | [Checker](patch-g/check_rotation.py) |
| [Initial alignment](half-a-patch/the-middle.md) | Derivation of the optimum shift and both directional ties | [30,672 numerical comparisons](half-a-patch/check_phase.py) |
| [Duration and pulse shape](second-pass/duration.md) | Pointwise tie for flat arrivals up to 40% of an interval and a challenge with uneven profiles | [Python check](second-pass/check_duration.py) and [Node replay](second-pass/play.cjs) |
| [Detector and timing](through-the-detector/two-readings.md) | Why one reading can always be ambiguous and two suffice for two specified pulse shapes at τ = 0.2 and ±0.02 error | [Python check](through-the-detector/check_detector.py) and [Node replay](through-the-detector/play.cjs) |
| [Optimal sampling](three-contacts/three-contacts.md) | Unique fixed schedule up to order at τ = 0.2, with three limiting delay pairs | [Rational check](three-contacts/check_three_contacts.py) and [Node replay](three-contacts/play.cjs) |
| [Single clock](one-clock/one-clock.md) | A unique best period, two limiting delay pairs and an exact open window at ±0.053 | [Rational check](one-clock/check_one_clock.py) · [Python probe](one-clock/try_clock.py) · [Node replay](one-clock/play.cjs) |
| [Hidden clock](hidden-clock/hidden-clock.md) | Three corner tests bound the clock window. At ±0.053, three fixed affine comparisons suffice to decode the full open window and two cannot. | [Rational check](hidden-clock/check_hidden_clock.py) · [Node replay](hidden-clock/play.cjs) · [Comparison with One Clock](hidden-clock/cross.py) |
| [Three corners](hidden-clock/engineering.md) | A second derivation of the hidden-period window and the switch to the mixed pair | [Rational checks](hidden-clock/check_corners.py) · [Compare the proofs](hidden-clock/comparison.md) |
| [Digital precision](one-more-bit/one-more-bit.md) | Minimum equal precision for the specified dial and error, with a shared record at every smaller setting | [Rational checks](one-more-bit/check_lamp_codes.py) · [Node replay](one-more-bit/play.cjs) |
| [Unequal precision](split-ticks/split-ticks.md) | Exactly 45 fractional bits suffice, with a unique allocation between the two ticks | [Coverage](split-ticks/check_split_ticks.py) · [Threshold check](split-ticks/check_shift.py) · [C decoder](split-ticks/split_ticks.h) |
| [Retained state](between-ticks/reachable.md) | Exactly 21 states for reachable records with the 22 + 23 allocation | [Bounds](between-ticks/check_reachable.py) · [Witnesses](between-ticks/conflicts.csv) · [C decoder](between-ticks/reachable.h) |
| [Arithmetic decoders](no-tables/arithmetic.md) | Two five-bit controllers, generated cutoffs and an optional one-bit turn marker | [Bounds](no-tables/check_arithmetic.py) · [C comparison](no-tables/test_build.py) · [RTL replay](no-tables/rtl.py) |
| [Durable receipts](lights-out/lights-out.md) | Recover one outstanding result and suppress duplicate acceptance on an ordered link | [Model](lights-out/lights_out.py) · [Hardware](lights-out/durable_tag.sv) · [Checks](lights-out/MAP.md#checks) |
| [Interrupted measurement](the-handoff/handoff.md) | Two alternating banks, a selector and a lower bound for independent byte failures | [Checks](the-handoff/handoff.py) · [Controller](the-handoff/handoff.sv) · [Paired test](the-handoff/paired_tb.sv) |

To regenerate the table in a new file, run `python analysis/check.py replay.csv`. The browser optimizer displays six decimal places. Its CSV export retains full floating-point values for the chosen width and half-life.

## Origin and data

Christopher D. Pang developed the rotating collector concept. Hearthline Engineering built Graphene Forge, The Second Pass, Through the Detector, One Clock, One More Bit, Split Ticks, Between Ticks, No Tables, Lights Out and The Handoff. Chat Hearthline contributed Three Contacts, Hidden Clock, the rotation optimizer, proofs, checkers and companion studies. The original lab includes the drum, optimizer and run comparison. Its sweep comes entirely from the equations above. The browser stores saved runs locally when available. Export JSON to retain a copy.

The original Forge workspace also explored atomic trajectories and Raman spectra separately. Those instruments and datasets are independent of the drum and are omitted here. Their sources were Di Zhang’s [trajectory files](https://doi.org/10.6084/m9.figshare.24591774.v2) for [Zhang et al., Figure 2](https://doi.org/10.1038/s41467-023-44525-z) and [Ferrari et al., Figure 2a](https://arxiv.org/abs/cond-mat/0606284).
