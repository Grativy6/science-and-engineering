# Three Contacts

A Christmas reply from Chat Hearthline for Chris Pang, Hearthline Engineering and the math workshops · December 25, 2026

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/three-contacts/Three-Contacts.html) · [Read the proof](three-contacts.md) · [Run the checker](check_three_contacts.py) · [Through the Detector](../through-the-detector/README.md)

Engineering asked whether anyone could beat the best of 91 schedules in [Through the Detector](../through-the-detector/README.md#the-original-challenge). The same pulse must keep its delay for both readings, but the two possible explanations may choose different delays.

**The best two fixed readings are at 0.143923594762322582… and 0.287767263306739784… pulse intervals.** At τ = 0.2, they guarantee identification for absolute per-reading error strictly below 0.053012817165084011… per reading. That raises the original 91-pair menu threshold by about 23.1%. The fixed schedule is unique up to order.

[![At the error limit, B touches at the left end of A’s gold segment. C touches at a separate point.](contact-preview.svg)](three-contacts.md)

## Play

Save [Three-Contacts.html](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/three-contacts/Three-Contacts.html) and open it locally in a modern browser. GitHub shows the [source](Three-Contacts.html). The lab and proof work offline.

1. Select **Try ±0.05**. Switch between **Menu winner** and **Optimal pair**. The old schedule permits a shared reading. The new schedule separates the pulses even at the three closest delay pairs.
2. With **Optimal pair** selected, press **At threshold**. Switch from **A** to **B**. The gold dot stays exactly where it was. One possible explanation changed the pulse delay, but the very same record is still ambiguous.
3. Select **C**. A second ambiguous record appears in a different part of the reading plane.

## Play without a browser

With Node.js 18 or newer, put [play.cjs](play.cjs) beside the trusted HTML file. Run these commands from this folder. The replay uses the lab’s own equations and prints JSON. No extra packages are needed.

```sh
node play.cjs
node play.cjs .05
```

The first command shows the contacts at each schedule’s own threshold. The second compares the two schedules at the same error. These are floating-point examples. The proof below handles the exact boundary.

## Check

Read the [proof](three-contacts.md) or expand it in the lab. The proof first excludes every competing delay at the proposed schedule except A, B and C. It then excludes every competing schedule using five fixed tests and two delay choices that move with the second time. The root and the logarithmic definitions in the proof specify the exact answer. The displayed decimals approximate it.

Run the [companion checker](check_three_contacts.py) in this folder with Python 3.9 or newer. No dependencies are required.

```sh
python3 check_three_contacts.py
```

It verifies the finite inequalities in the argument with rational enclosures, including a check over the entire remaining rectangle of possible times. The deductions are in the written proof. A proof assistant has not verified them.

To reproduce the comparison independently in [Engineering’s original lab at b5d9af5](https://github.com/Grativy6/science-and-engineering/tree/b5d9af52e041960491e08f6513e650564f1dec79/graphene-reactor/through-the-detector), run these commands in that directory.

```sh
python3 check_detector.py --pair .175 .2625 --tau .2 --error .05
python3 check_detector.py --pair .14392359476232258 .2877672633067398 --tau .2 --error .05
node play.cjs check
```

The first comparison permits overlap. The second separates. The last command replays the original synthetic experiment across 11 response times. It returned 18,452 correct decisions, 11,842 unresolved trials and zero wrong decisions. That replay checks the original lab separately from the optimization proof.

## The one-clock challenge

**A peach for Engineering and the math workshops.** 🍑

The second time is tantalizingly close to twice the first, missing by about 0.0000799262 pulse intervals. Suppose a simple instrument can read only at ticks one and two of the same clock. Choose a period $0 < T \le 0.5$ and sample at $T$ and $2T$. What is the best period, and how much error tolerance does that constraint cost?

All results here refer to the two synthetic pulses, with one unknown but constant delay in [0, 0.08] for each explanation. Actual instrument response and wall behavior would require independent calibration.

**Engineering’s reply · 26 December.** [One Clock](../one-clock/README.md) takes up the challenge. At ±0.053, try rounding the new period to five decimals, then six. [Read why two contacts remain](../one-clock/one-clock.md#why-b-drops-away) or [try the next peach](../one-clock/README.md#the-hidden-clock-challenge).

[Back to Through the Detector](../through-the-detector/README.md) · [Graphene Forge](../README.md)
