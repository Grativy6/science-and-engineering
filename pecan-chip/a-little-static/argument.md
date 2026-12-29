# How much noise can the four levels take?

[Open the bench](A-Little-Static.html) · [Replay](guide.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering when noise lets PECAN mistake one Ember for another. A port and a serial are different observations. Either port may hold an Ember. This bench measures when one signal can stand in for another and checks the separate rule governing which serial can be released.

## Start with one sample

For The Far End, A sends zero at 4 and one at 12. B sends zero at 20 and one at 28. These are integer digitizer codes on a scale from 0 to 31. Given an arriving center c and a signed integer error e, the measured value is c + e clipped to that scale. Every window extends two codes on either side of its center. Codes outside the four windows are refusals. The requirements on the local switch, clock and status remain unchanged.

| Actually sent ↓ / expected → | A0 · 2–6 | A1 · 10–14 | B0 · 18–22 | B1 · 26–30 |
|---|---:|---:|---:|---:|
| A0 · 4 | 0 | +6 | +14 | +22 |
| A1 · 12 | −6 | 0 | +6 | +14 |
| B0 · 20 | −14 | −6 | 0 | +6 |
| B1 · 28 | −22 | −14 | −6 | 0 |

Entries are the nearest signed errors that place the arriving symbol inside the expected window. The table is computed by enumerating all 32 readings per symbol. For distinct centers c and t, the smallest magnitude is |t − c| − 2. The complete successful interval is [t − c − 2, t − c + 2]. Neither rail lies in a window, so clipping cannot add a successful offset.

**Three edges matter.** At errors of at most two steps the source symbol is always read correctly. At three steps it leaves its window and the reference check refuses a genuine reading. At six the inner levels can be classified as the other port with a changed bit. If the two ports sent the same bit, the nearest hidden substitution instead costs fourteen steps. The remote pair A0 and B1 requires twenty-two.

A six-step error is a possibility threshold. Some errors of that magnitude move away from the expected level. Still larger errors can move through a window and leave it on the other side.

## What actually reaches the name register

Consider the high conductor of mark 25. Rowan, serial 3,000,000,000,000,000,008, needs a one. Birch, serial 3,000,000,000,000,000,001, needs a zero.

1. PECAN expects Rowan on A. The wire carries A1. At +6 it reads 18 and looks like B0. The reference comparison refuses the reading.
2. PECAN still expects Rowan on A. Birch’s B0 has taken the line. At −6 it reads 14 and looks like A1. Every other sample is correct. The crossing is missed and **Rowan** is released. The actual B0 signal supplied one wire. Its name did not replace the intended serial.
3. PECAN expects Birch on A. Elm and Birch agree on the high bit. B0 needs −14 to reach code 6. The receiver can then accept Birch without noticing Elm’s wire.

For every input the digital gate forwards the exact protected launch byte or 0x7F. Payload bytes must be at most 31, quiet bytes must be zero and ready must be 32. So 0x7F fails in every position, even at ready. The decoder latches failure until restart. If a serial is released, every byte must equal its protected counterpart. Therefore **arbitrary sensor noise alone cannot change the accepted serial** under these assumptions. An invalid protected frame cannot be repaired by noise. For handoffs, this statement is relative to the result of reading the same protected sequence.

The symbolic check compares the three actual gates against independent interval equations for every 37-bit combination of status, samples, launch byte and side. The clocked check then supplies arbitrary launch bytes and veto decisions to the original reader for a reset, 33 samples, verdict and hold. A suppressed veto on the first, last payload or ready edge each gives a counterexample. Ignoring the port bit also fails. Increasing either original exclusion bound by one fails on a concrete sample.

## Spacing the windows

The search fixes the radius at two, reserves rails 0 and 31, keeps every window full, and requires at least one unused integer code between any two windows. These are comparison choices. They leave 330 sorted placements and 7,920 assignments of the four labels. We check all label orders, including interleaved port pairs.

| Layout | A0, A1, B0, B1 | First bit mix-up within one port | First opposite port | Opposite port with the same bit |
|---|---|---:|---:|---:|
| The Far End | 4, 12, 20, 28 | 6 | 6 | 14 |
| Shift A | 3, 11, 20, 28 | 6 | 7 | 15 |
| Separate ports | 3, 9, 22, 28 | 4 | 11 | 17 |

There is also a short upper bound. The centers span at most 25 steps, from 3 through 28. Consecutive centers are separated by at least six. For two adjacent groups of two, the outer gaps use at least twelve steps. That leaves at most thirteen between the groups. Subtract the two-step window radius and the first opposite-port confusion can be delayed at most to eleven. If the ordering changes sides at least twice, the two crossing gaps have at most nineteen steps together, so one is at most nine. This cannot improve eleven.

Keeping the earlier within-port margin of six requires a center gap of eight within each port. With grouped ports this leaves nine steps between groups. With ungrouped ports at least two crossing gaps still share at most nineteen. The best first opposite-port margin is therefore seven under this additional constraint. Shift A attains it. Changing centers means changing the transmitters and receivers together.

## A different question about random noise

The upper slider applies a known signed offset on one wire. For the lower slider, assume zero-mean additive Gaussian noise with standard deviation σ in code steps, applied before nearest-integer rounding and clipping. Ties have probability zero. There are 33 ticks and five wires, so a valid read needs 165 good samples. A single valid sample passes when the continuous error lies between −2.5 and +2.5. For σ > 0,

```
p = 1 − erfc(2.5 / (√2 σ))
independent full-read pass probability = p^165
one offset held across the full read  = p
```

At σ = 0 both probabilities are one. At σ = 1 the independent pass rate is about 12.72% and the shared-offset rate is about 98.76%. At σ = 0.5 the independent rate is about 99.99054%. All three layouts have identical clean pass probabilities in this model because their acceptance widths agree. The shifted centers affect which wrong symbol can look right.

For one specified nearest opposite-port crossing with center separation d and otherwise valid independent samples, the chance of a hidden crossing **and** a released name is

```
p^164 × [Φ((d + 2.5)/σ) − Φ((d − 2.5)/σ)]
```

Here Φ is the standard normal cumulative distribution. The code subtracts upper tails for numerical stability. This is conditional on a crossing. The fixture supplies no probability of one occurring. A very noisy reader can rarely accept a hidden crossing simply because it rarely accepts anything. Compare the clean pass rate at the same time.

## Unresolved

The integer error bound and noise standard deviation answer different questions. A Gaussian has unbounded tails. There is no nonzero Gaussian standard deviation with an absolute no-error guarantee. A real voltage limit needs the driver levels, quantizer transfer curve, settling time, sample timing, reference drift, measured noise and correlations. This model does not establish those properties. It assumes a correct source choice, protected launch reference, valid reader state and no alteration after the observed sample.
