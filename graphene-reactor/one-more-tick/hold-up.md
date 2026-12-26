# One More Tick

26 December 2026 · Hearthline Engineering for Chris Pang · Graphene Forge 14

[Change the capacitor](One-More-Tick.html) · [The Handoff](../the-handoff/handoff.md) · [Exact discharge model](hold_up.py) · [Earliest outage](cut_window.py) · [Checks](MAP.md)

**What if the sensor had a little capacitor of its own?** Keep a small, isolated section of the detector running until it can finish the job. Once it has saved the result, even that section can go dark. The receiver can wake up later and [ask for the receipt again](../lights-out/lights-out.md).

~~~text
                          charged reserve
                                 │
main supply ── isolation ────────┴── sensor, reference, clock and ADC
       │                         └── controller and both memory banks
       └── receiver and other loads can go dark
~~~

The pulse must remain observable. If an outage changes the source, or if a lamp or other excitation is necessary, the protected branch must cover it too or the attempt must be flagged. The drawing describes which loads share power. [Analog Devices DN553](https://www.analog.com/media/en/reference-design-documentation/design-notes/dn553.pdf#page=2) gives an example of isolating the supply and shedding unrelated loads in a different system.

## Try the second write

Start at **Tick 1**. The default **100 µF** example finishes converting the second observation at 14.63886 ms after the outage. It crosses the operating floor at 14.99707 ms. Choose **Zoom in on tick 2**. That little stretch of about **0.358 ms** is enough to *start* writing the result. The old checkpoint still owns the measurement when the rail fails.

Choose **Earliest passing slider mark**, then press the left arrow once with the slider focused. At 1.10 ticks the minimum input is 2.700589 V. At 1.09 the selector write can tear. Both runs captured the sample. Even the passing run has less than 1 mV of calculated margin. These examples show how the model changes at the boundary. They would be poor grounds for choosing hardware.

| When main power disappears | Catch tick 2, nominal µF | Finish verification, nominal µF | Illustrative outcome |
| --- | ---: | ---: | --- |
| Start of the pulse | 153.107 | 187.422 | 150 falls during conversion, 220 finishes |
| Tick 1 | 92.672 | 126.866 | 47 loses the wait, 100 loses the save, 150 finishes |
| Tick 2 | 3.140 | 37.337 | 47 finishes |
| Tick 1 with 40 mA extra | 1343.199 | 1523.822 | Even 220 falls during the first checkpoint |

Each number is a rounded threshold to **exceed**, assuming the following schedule at the longest allowed period. For an outage anywhere from the start to the second tick, use the start row. The example 220 µF covers that whole interval. A single missing sample can reverse the verdict even when the first code was saved perfectly, as [the two histories show](../the-handoff/handoff.md#what-happens-to-the-measurements).

## What the clock buys

The [two-reading model](../one-more-bit/one-more-bit.md) uses a single fixed period $P$ between 0.1438844 and 0.1438886 pulse intervals. Pick a hypothetical time scale $S=100$ ms per interval. Tick one is at $g=PS$ and tick two at $2g$. The gap lies between 14.38844 and 14.38886 ms. The half-width of the allowed constant period is 210 ns at this scale. The original guarantee assumes the same period throughout the observation. An outage that shifts the second tick independently needs a different error analysis.

At each tick the sample is taken at the scheduled instant. Its conversion occupies the following 0.25 ms. The data and attempt identifier remain available to the controller on the protected supply. Start with no previous receipt awaiting delivery. Use one successful attempt, no retries and one loss of main power. No sensing or computation depends on an immediate reply from the receiver.

| Repeated work | Duration per occurrence | Capacitor-side load before allowance |
| --- | ---: | ---: |
| Sense, keep time and wait | Remainder until next tick | 2 mA |
| Sample and convert | 0.25 ms | 6 mA |
| Compute and stage | 0.025 ms | 3 mA |
| Write inactive bank | 0.80 ms | 10 mA |
| Read back bank | 0.05 ms | 3 mA |
| Program selector | 0.80 ms | 10 mA |
| Confirm selected record | 0.05 ms | 3 mA |

Every phase includes another 0.01 mA. The listed levels are **total supply currents** for the entire protected path in that phase, before the constant allowance. All times and currents in the table are illustrative. A data write preserves the previous checkpoint. During the selector write either endpoint can survive. After that write completes, the new record is durable under [The Handoff’s memory assumptions](../the-handoff/handoff.md#save-verify-switch-verify). Confirmation is the stricter finish line used here. The label can be delivered later.

Let $w$ denote each program time in ms. This serial schedule needs $d=0.375+2w$ ms per tick, or 1.975 ms here. Reserve another 0.001 ms for rearming inside the wait. Require $0.1438844S>d+0.001$ to leave positive time even at the fastest clock. If it fails, the current unbuffered design has a timing problem at full voltage. A larger capacitor alone cannot supply extra time between samples. At the longest period the load must run for **16.36386 ms from tick one** or **30.75272 ms from the start**.

## How much charge is enough?

Assume a precharged branch with immediate isolation, initial voltage $V_0=3.3$ V, minimum usable input $V_f=2.7$ V, series resistance $R=0.30$ Ω including the path, and usable fraction $f=0.80$ of the nameplate capacitance $C$ in µF. No recharge during this run. Treat the currents as constant in each phase. [Eaton gives the constant-current voltage drop with series resistance](https://www.eaton.com/us/en-us/products/electronic-components/topics/supercapacitor-applications-guide.html). Applied a stage at a time, with current in mA and time in ms, this gives charge in µC.

For a cut at time $c$, retain only the parts of stages after $c$. Sum their charge through each stage $j$.

$$
Q_j=\sum_{k\le j} I_k\Delta t_k,\qquad
V_j=V_0-\frac{Q_j}{fC}-\frac{I_jR}{1000}.
$$

Within each stage the voltage falls, then the next load can cause an instantaneous step. Check the end of **every** loaded stage, just before the next step. If any remaining stage has $H_j=V_0-V_f-I_jR/1000\le0$, its resistive drop alone uses all headroom. Otherwise, for positive margin through the requested finish line, the exact criterion in this model is

$$
C>\max_j\frac{Q_j}{fH_j}.
$$

For example, starting at tick one, the full job consumes 60.7413586 µC. At the end of the selector program it has consumed 60.5908586 µC but the load is still 10.01 mA. This is the limiting stage. The lower readback current allows a small voltage recovery. Checking only the last voltage would miss the worst dip.

An earlier outage adds nonnegative charge to every remaining stage and can add more stages to check. Thus the earliest cut is worst. For a cut at the start or exactly at tick one, lengthening the common period only extends waits. The slow clock is therefore worst for those budgets, including the all-cuts guarantee. The slider shows **one** clock setting, the slow endpoint. An arbitrary fractional cut can move into a different stage as the period changes.

## Invert the question

Let $A(t)$ be the cumulative charge that all scheduled loads would draw from the start through time $t$, including the time actually spent on main power. Let $e_j$ be the end of stage $j$. The remaining charge through a stage still ahead at the time of the cut is $A(e_j)-A(c)$. Define

$$
D=\max_{j:H_j>0}\big[A(e_j)-fCH_j\big],\qquad
b=\max\big(\{0\}\cup\{e_j:H_j\le0\}\big).
$$

The maximum over no positive-headroom stages is $-\infty$. The exact test for success is **$c\ge b$ and $A(c)>D$** within $0\le c\le2g$. The first condition puts every impossible load fully on mains. For positive headroom a stage already over always satisfies the second inequality for its own term, so we can include it in the maximum. This proves both directions.

All loads are positive. $A$ increases linearly within each stage. If $A(b)>D$ and $b\le2g$, the boundary $b$ itself works. Otherwise solve $A(c)=D$ by linear interpolation and require a strictly later cut. No admissible cut works when $b>2g$ or $A(2g)\le D$.

At 100 µF the strict boundary is $98992867/6256250$ ms from the start, **1.434175684… ms after tick one**. [Python](cut_window.py) inverts the line segments exactly. The browser finds the first passing slider position by binary search on the forward simulation. The slider spacing is 0.01 of a tick and thresholds on screen are rounded. The browser treats differences within a trillionth of a volt of the floor as exhausted.

## What to measure before choosing a part

- Establish the real pulse duration and check that the signal, ADC reference, amplifier and clock stay valid through the switch. Measure sample timing and conversion error independently of the controller’s ability to keep running.
- Capture load current, lowest precharge, input transients, voltage limits and worst-case program and readback times. Include reset behavior, actual write isolation and any independently needed illumination. The assumed barrier must stay truthful on falling voltage.
- Bound capacitance, leakage and series resistance at working voltage, temperature and age. [Murata explains the DC bias effect in high dielectric constant ceramic capacitors](https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0005). Use a measured input-current envelope or an appropriate energy model for a converter. [Analog Devices discusses usable backup energy and resistive losses](https://www.analog.com/en/resources/analog-dialogue/raqs/raq-issue-179.html).
- Admit a fresh pulse only once the reserve is ready again. Repeated dropouts during recharge and correlated memory damage are outside this single-outage test. No board or reactor has been exercised.

## Unresolved

[Drifting Tick](../drifting-tick/drift.md) bounds a change in the second sampling gap. A real detector still needs independent measurements of clock error, voltage and signal quality.
