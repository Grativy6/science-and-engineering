# Split Ticks · Which reading gets the extra bit?

26 December 2026 · Hearthline Engineering for Chris Pang · [Play the split](Split-Ticks.html) · [C header](split_ticks.h) · [Exact checks](MAP.md)

**Exactly 45 fractional bits in total are necessary and sufficient.** The unique least-cost ordered allocation is **22 on tick one, 23 on tick two**. This is a statement about two fixed uniform grids with the same noise, calibration and rounding rules as [One More Bit](../one-more-bit/one-more-bit.md). The bound concerns the two prescribed binary grids. Other encoders remain open.

The earlier 23 + 23 result still holds for equal precision. The new question allows different precisions. The same two pulse histories make the importance of the order visible.

| Bits on ticks one and two | Middle-heavy M | Ends-heavy E |
| --- | --- | --- |
| 23 + 22 | (2307852, 2716205) | (2307852, 2716205) |
| 22 + 23 | (1153926, 5432411) | (1153926, 5432409) |

In the second row the first code sets the cutoff to **5432410**. Tick two lands one code above it for M and one below it for E. These examples demonstrate a failure and a successful decision. The arguments below establish the minimum and the guarantee over all admissible histories.

## Model

Use the [hidden-period notation](../hidden-clock/engineering.md#model) with $c=2/5$, $a=e^{7/16}$, $L=e^{2/5}$, $p=c(2+a)$, $q=c(3-a)$, $j=ca^3$, $f=q+j$ and $h=p/(2c)$. The two pulse shapes exchange outer and middle rates $2c$ and $3c$ across four equal slices of width 0.0875. The detector starts at zero with time constant 0.2. A hypothesis uses one period $P$ from 0.1438844 to 0.1438886, samples at $P,2P$ and keeps one delay from 0 to 0.08. The two hypotheses may differ in both. Write $l,r$ for the low and high values of $e^{5P}$. Let $X,Z$ be those coordinates for M and E, with delay coordinates $u,v$ in $[1,L]$.

Add a separate error in $[-e,e]$ to each sample, $e=0.053$. Then multiply by $2^{b_i}$ and round to the nearest integer, with ties to even and no clipping. The cost is $b_1+b_2$ for nonnegative integers fixed in advance. At 22 + 23 set $N=2^{22}, Q=2^{23}=2N$. The codes are I and J. All allowed records here satisfy $0\le I<N,0\le J<Q$ by the range estimates in the checker.

## The implementation

If $I<1153926$, report M. Otherwise report M when **any** of these holds, and E when all three fail.

| Branch | Test |
| --- | --- |
| A | $J\ge6398899$ |
| B | $J\ge I+4451542$ |
| C | $J\ge I+\lceil I/2\rceil+3701521$ |

Each test is a cutoff for J, so calculate the lowest applicable cutoff when I arrives. After that a single unsigned comparison suffices. The half term is a one-place right shift of $I+1$. No clock estimate, lookup table, multiplication or floating-point operation is needed in this version.

The [C code](split_ticks.h) returns an invalid result for out-of-width input. A pair in range is assumed to be one of the two permitted shapes. The arithmetic does not detect other sources.

## Why the rule works

A and B follow the same response-piece bounds as the [equal-precision decoder](../one-more-bit/one-more-bit.md#why-the-tests-work), with separate allowances $e_1=e+1/(2N)$ and $e_2=e+1/(2Q)$. The [base checker](check_split_ticks.py) verifies the following strict margins. It also verifies the C branch by a different, multiplication-based comparison.

| Score | Upper bound for E | Lower bound for M on that branch | Integer cutoff |
| --- | ---: | ---: | ---: |
| $J$ | < 6398898 | > 6398900 | 6398899 |
| $J-I$ | < 4451489 | > 4451595 | 4451542 |

M needs the A branch when its second tick falls in the last slice, B when both ticks are in the middle, and C when its first tick is in the first slice and its second in the middle. The two columns for E hold for every E history. We now prove C including the rounding boundaries. Replacing both grids by arbitrary additional noise would discard useful information here.

### The lowest possible E column

Write $x_0=3c(1-L/l)-e$ and $y_0=2c-qL/l^2+e$. These describe E with the shortest period, maximum delay and noise $(-e,+e)$. E’s first reading decreases with delay and increases with period on the two possible pieces. Its noisy first value is therefore at least $x_0$. The nearest integer to $Nx_0$ is $I_0=1153926$, strictly inside its cell. Any lower I rules out E.

Let $d=I-I_0\ge0$. The C cutoff becomes $5432410+\lceil3d/2\rceil$.

### C admits every remaining M

On this branch the ideal readings obey $M_2=3c-h(2c-M_1)/X$. Given I, we have $M_1\ge (I-1/2)/N-e$. Minimizing over the clock and second-coordinate errors gives

$$
J\ge Q\left[3c-\frac h l\left(2c-\frac{I-1/2}{N}+e\right)-e\right]-\frac12.
$$

The right side exceeds 5432409.91 at $d=0$ and has slope $2h/l>1.5$. Since J is an integer and $\lceil3d/2\rceil-3d/2$ is at most one half, J reaches the stated cutoff. This is where a one-code mistake matters. M at the shortest period with delay 0.078836241 and noise $(+e,-e)$ actually reaches the record (1153926, 5432410). A cutoff one higher would miss it.

### C rejects E

For $d\ge1$, a single supporting line suffices. For the noisy values before rounding, $y\le y_0+(5/8)(x-x_0)$. To see this, maximize $E_2-(5/8)E_1$ before noise. It is convex in $v$ and so maximized at 1 or $L$. For $v=1$ its maximum is at $Z=r$. For $v=L$ the maximum is at $Z=l$. The latter is larger, as checked by the two derivative signs and the endpoint comparison in [check_shift.py](check_shift.py). Allowing the worst noise gives the stated line.

After rounding, $J\le Q[y_0+(5/8)((I+1/2)/N-x_0)]+1/2$. This line starts below 5432410.19 and rises by 1.25 per column. Already at $d=1$ it is below $5432410+1.5d$, and stays below thereafter.

For **the first column only**, put $R=(I_0+1/2)/N+e$. The ideal first E value cannot exceed R. Since $R<3c(1-1/a)$, tick one must be in the first slice. Tick two is then in the middle because $Z<a^2$. Thus $v/Z\ge1-R/(3c)$, and $v/Z^2=(v/Z)^2/v\ge(1-R/(3c))^2/L$. This forces

$$
J\le Q\left[2c-\frac q L(1-R/(3c))^2+e\right]+\frac12
<5432409.978 .
$$

So E ends at 5432409 or below while M starts at 5432410 or above. This proves the decision across all allowed periods, delays, noise and ties.

## Why a cheaper split cannot work

Use M period 0.1438844 and E delay 0.08 in all six rows. Other values are exact decimal inputs. A shared noisy reading means choose the errors to reach that same value for both shapes before rounding. In every other coordinate take M errors $(+e,-e)$ and E errors $(-e,+e)$.

| Ordered allocation covered | M delay | E period | Shared noisy reading before rounding |
| --- | ---: | ---: | --- |
| $b_1\le20$ | 0.07883632 | 0.1438844 | Tick two = 0.647593596 |
| $b_2\le20$ | 0.078836216 | 0.1438844 | Tick one = 0.275117355 |
| $b_1=21$ | 0.07883628 | 0.14388446 | Tick two = 0.647593706 |
| $b_2=21$ | 0.07883609 | 0.14388447 | Tick one = 0.27511769 |
| 22 + 22 | 0.07883623 | 0.14388443 | Neither needed |
| 23 + 22 | 0.078836219 | 0.14388442 | Neither needed |

The shared value makes any precision on that coordinate useless for separating the two histories. The rational checker verifies that it is attainable and checks individual rounding cells for the other coordinate. It tests every cheaper precision separately since nearest-rounding cells need not nest. The last two rows collide on both specified grids.

The first four rows force both precisions to be at least 22. Among sums at most 45 this leaves just 22 + 22, 23 + 22 and 22 + 23. The first two fail. This proves **uniqueness**. The checker also indexes all 1,081 ordered allocations in the triangle and verifies the 1,080 rejecting examples.

## A smaller register between ticks

The cutoffs as I increases are zero, strictly increasing through $1153926\le I<1947357$, then constant at 6398899. Thus this decoder has exactly **793,433 distinct cutoffs**. A 20-bit index can carry one between ticks. The C header supplies optional hold and restore routines and reserves the all-ones index as invalid. The simpler route stores the 23-bit cutoff itself and compares immediately when J arrives.

For this particular function on the entire rectangular code space, different cutoffs give different answers for some J. A deterministic implementation preserving all those answers therefore requires at least 20 bits of state after tick one if the raw first code is discarded. The minimum for a classifier that only has to handle reachable records is a [separate question](README.md#the-reachable-records-challenge). The C reference uses ordinary unsigned 32-bit values. The bit counts concern information widths. No packed layout, measured chip power, fabricated converter or timing closure is claimed.

## Replay

Run <code>python -B check_split_ticks.py</code> and <code>python -B check_shift.py</code> in this folder with [One Clock’s arithmetic](../one-clock/check_one_clock.py) in the neighboring directory. The first uses an alternative branch C inequality $81J\ge140I+278475550$ with A and B. The second checks the shift version above. Both separate the allowed histories. They need not label arbitrary out-of-model inputs identically. [Tested scope, correction and replay](MAP.md).
