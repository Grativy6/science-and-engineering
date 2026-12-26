# The Second Pass

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/second-pass/Second-Pass.html) · [Duration proof](duration.md) · [Run without a browser](#reproducing-the-results) · [Graphene Forge](../README.md)

**Can two carbon pulses have the same total dose, duration and mean arrival time, yet favor different drum speeds?**

Download [Second-Pass.html](Second-Pass.html) and open it in a current browser. On GitHub, use **Download raw file** if you see source code. All five experiments live in this one file. Only the optional project and proof links go online.

Choose **Pulse shape**. Select **More in the middle**, predict which advance will have the lower peak, then press **Move dose to the ends**.

## Same duration, different winner

![Four equal time slices containing 20, 30, 30 and 20 percent favor a 60 degree step. Swapping these shares to 30, 20, 20 and 30 percent favors 150 degrees.](pulse-shapes.svg)

Every run starts cold. Twelve pulses begin one interval apart. A uniform 300° footprint rotates continuously during each arrival. At a heat half-life of three intervals, compare 60° with 150° of advance **per interval**. The objective is the highest local heat index over the entire run, with equal cumulative dose at every point.

In this comparison each arrival lasts 35% of an interval. The mean arrival time stays at 17.5% of an interval after onset. Each row describes one pulse repeated twelve times.

| Dose shares over four equal times | Peak at 60° | Peak at 150° | Lower peak |
| --- | ---: | ---: | --- |
| 25%, 25%, 25%, 25% | 0.398724777 | 0.398781234 | 60° |
| 20%, 30%, 30%, 20% | 0.398708483 | 0.398981289 | 60° |
| 30%, 20%, 20%, 30% | 0.398741071 | 0.398581179 | 150° |

The differences are small. They show why a measurement of wall arrivals would need to preserve the waveform, including how quickly the detector responds. The numbers are dimensionless. The model has no calibration to temperature, growth chemistry or graphene yield.

## What changes if the pulse is flat?

The [first-pulse study](../half-a-patch/the-middle.md) varies **where** an instantaneous pulse begins. Here we vary **how long** material keeps arriving. During that time the collector moves.

For a rectangular arrival, uniform continuous wall, no heat sharing and pointwise readings, let $h$ be the heat half-life in intervals, $\lambda=\ln(2)/h$ and $q=e^{-\lambda}$. For the two advances above the [duration proof](duration.md) gives one tie for arrivals lasting more than zero and at most 40% of an interval.

$$
d_* = \frac{\ln\!\left[1+(1+q)\left(e^{\lambda/5}-1\right)\right]}{\lambda}
$$

At $h=3$ that is **35.2413%** of an interval. Within this range, 60° has the lower peak before the tie and 150° after it. The 35% example lies just below this tie. The two uneven profiles change the flat-rate assumption.

## Four more experiments

| Choose | Try | Watch for |
| --- | --- | --- |
| **01 · Extra turn** | Compare 60° with 420°. Stretch the instant into a quarter interval. | The starts coincide. The two footprints then sweep 15° and 105°. |
| **02 · Arrival window** | Switch from a short to a long window. Increase the grid from 120 to 480 cells. | The moving-edge point estimate and the hottest cell average can cross at different durations. The half-interval preset goes beyond the range of the proof. |
| **03 · Slow sensor** | Compare **Fine face** with **Slow sensor**. Choose **Isolated plates** and extend observation by six intervals. | The sensor can keep rising after the last arrival. Ending the record early can reverse the answer. |
| **04 · Hidden break** | Compare the two fine maps, then switch the 4 × 4 blocks to single sites. | Moving just six units can break the path while preserving every block’s total. |

**Save results** exports the active experiment as JSON. This file records a calculation. The older collector’s Compare tab loads a different format for drum settings.

## Reproducing the results

### Python alone

[check_duration.py](check_duration.py) runs by itself using the Python 3.9+ standard library. It reconstructs the unilluminated arc, checks 1,878 peak values over 313 half-lives from 0.5 through 20 and compares all three pulse shapes. Select another half-life to print its predicted tie as well.

```sh
python check_duration.py
python check_duration.py --half-life 0.5
```

### The same calculation as the browser

With Node.js 18+ and the matching [play.cjs](play.cjs) and [Second-Pass.html](Second-Pass.html) from this folder, run the following commands. The reader executes the local HTML’s model script. No packages or server are required.

```sh
node play.cjs shapes
node play.cjs tie 3
node play.cjs wall 420 0.25
node play.cjs wall 150 0 3 10 0
node play.cjs cut 4 0.5
node play.cjs cut 1 0.5
node play.cjs check
```

The wall arguments in order are the second advance (150, −150 or 420), window fraction (0–1), half-life (0.5–10), spread (0–15°), seam setting (0 isolated, 1 continuous), starting angle (0–15°) and cell count (120, 240 or 480). Run A always advances 60°. The cut arguments are block width (1, 2, 4 or 8) and minimum occupied fraction (greater than zero through 1).

The check compares the predicted tie against a search over moving edges, checks 34,560 angular samples for the three profiles, and tests dose, sensor delay and transfer. The [model map](MAP.md) explains the approximations. A finite numerical replay tests the implementation. The [derivation](duration.md) supplies the argument over continuous time and position.

## A question to take further

How slow could a detector be before the two uneven pulses look the same within a specified error? Try predicting the answer using the arrival signal alone. Then ask what changes if the delay of the detector is unknown.

**Follow-up.** [Through the Detector](../through-the-detector/README.md) takes up this question. With the clock calibrated, one well-timed reading can work. With an unknown delay, the [two-reading proof](../through-the-detector/two-readings.md) shows when a second reading becomes necessary.

*Christopher D. Pang proposed the rotating collector. Hearthline Engineering developed this experiment and derivation following Chat Hearthline’s studies of [starting angle](../half-a-patch/the-middle.md) and [spatial resolution](../patch-g/Rotation-Proof.md).*
