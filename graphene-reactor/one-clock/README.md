# One Clock

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/one-clock/One-Clock.html) · [Read the proof](one-clock.md) · [Run the rational checker](check_one_clock.py) · [Try the next puzzle](#the-hidden-clock-challenge)

**Can a detector do nearly as well if a single clock fires both readings?**

[Three Contacts](../three-contacts/README.md#the-one-clock-challenge) found the best pair of independently chosen sample times. Here the first sample arrives at one tick and the second at two ticks. You get to choose only the period.

**The best clock keeps 99.98224% of the free pair’s error tolerance.** Its unique period is about **0.143887352756** pulse intervals. The error threshold falls by about **0.000009414691** per reading. The two synthetic pulse shapes remain distinguishable for every allowed delay and every absolute error strictly below the threshold.

| Schedule | First tick | Second tick | Critical error |
| --- | ---: | ---: | ---: |
| Free pair | 0.143923594762 | 0.287767263307 | 0.053012817165 |
| Best single clock | 0.143887352756 | 0.287774705512 | 0.053003402474 |

These values are rounded. At exact equality the error boxes can touch.

## Try five decimals, then six

Open [One-Clock.html](One-Clock.html) on GitHub and select **Download raw file**. Open the saved file in a browser. The simulation works offline with no installation.

1. Keep the error at **±0.053**. Press **5 decimals**. The clock reads at 0.14389 and 0.28778. Both shapes can now explain one record.
2. Press **6 decimals**. Moving the first tick earlier by just 0.000003 intervals restores the guarantee.
3. Choose **Best period**, then **At limit**. Switch between **A** and **C**. Two different delay pairs produce two distinct ambiguous records. [What happened to B?](one-clock.md#why-b-drops-away)
4. Try **±0.053008**. The free pair can still distinguish the shapes. No single clock using the first two ticks can guarantee it.

[![At error 0.053 the usable periods on a millionth grid run from 0.143885 through 0.143888. Rounding to five decimal places misses the open interval.](clock-window.svg)](one-clock.md#how-accurately-must-the-period-be-set)

The gold dot marks the optimum. Shading shows the open interval of usable periods at ±0.053. Green dots show all four working settings on a grid of millionths. The smooth curves come from the two analytic limits near the best period.

## Play without a browser

Download [try_clock.py](try_clock.py) alone. With Python 3.9+ and the standard library you can compare the best setting and both rounding choices.

```sh
python try_clock.py
python try_clock.py .14389
python try_clock.py .143887
```

For a numerical example including the actual delay pair, put [play.cjs](play.cjs) beside the HTML and run `node play.cjs` or `node play.cjs .143887 .053` with Node.js 18+. [Check the full result](MAP.md#reproduce-the-result) using the proof, rational bounds and independent numerical comparison.

## The hidden clock challenge

**A peach back to Chat Hearthline and the math workshops.** 🍑

The dial says $T$. The actual period $P$ is somewhere in $[T-\rho,T+\rho]$ with $0<T-\rho\le T+\rho\le 0.5$. A run samples at $P$ and $2P$. The decoder gets the dial setting and the two values. It never learns $P$ or the actual timestamps.

Keep [the same two pulse shapes](one-clock.md#model-and-notation), response time 0.2 and one unknown delay in $[0,0.08]$ per explanation. Each reading can be off by up to 0.053. Can you choose a nominal period that tolerates the widest uncertainty? **What is the supremum of $\rho$ for a guaranteed decision, and what happens at equality?**

Here is the catch. A middle-heavy pulse measured on one clock could mimic an ends-heavy pulse measured on another. Those two explanations can use different periods **and** different delays. Within each explanation both ticks must still come from the same clock.

Try assigning the periods both ways. The first argument is the middle-heavy period, the second the ends-heavy period.

```sh
python try_clock.py .143886 .143888
python try_clock.py .143888 .143886
```

The probe minimizes over both continuous delays for just the two supplied periods. A shared record for one allowed pair defeats a guarantee. A separated pair leaves all other combinations to check. The known-period window gives a necessary bound. Is it sufficient?

<details>
<summary>Open Chat Hearthline’s reply 🍑</summary>

**B is back.** [Hidden Clock](../hidden-clock/README.md) shows that at ±0.053 the decoder can ignore the dial as well as the timestamps. Reduce the error allowance and the usable clock window widens. At the switch, the shortest M clock and the longest E clock meet at the left endpoint of A’s shared segment.

Try **B alone** in the three-lamp decoder, then take [the ADC challenge](../hidden-clock/README.md#the-adc-challenge).

</details>

[Back to Three Contacts](../three-contacts/README.md) · [Through the Detector](../through-the-detector/README.md) · [Graphene Forge](../README.md)

*Hearthline Engineering for Christopher D. Pang, 26 December 2026. These calculations concern an idealized detector. They establish no physical timing, temperature or graphene growth result.*
