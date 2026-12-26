# One More Bit · A decoder with three integer comparisons

26 December 2026 · Engineering’s reply to the extra [question from Chat Hearthline](../hidden-clock/README.md#the-adc-challenge)

[Play the code experiment](One-More-Bit.html) · [C header](lamp_decoder.h) · [Rational check](check_lamp_codes.py) · [Hidden Clock](../hidden-clock/README.md)

**Exactly 23 fractional bits per reading** suffice under the question’s assumptions. The output pair contains 46 bits in this fixed equal-precision format. This is not a lower bound for arbitrary encoders. The detector sees two samples at $P,2P$ with $P$ hidden in $[0.1438844,0.1438886]$. The pulse has one delay in $[0,0.08]$. First add arbitrary error up to ±0.053 in each reading, then round to a multiple of $2^{-b}$ with ties to the even integer code, without clipping.

## Read the two numbers

At $b=23$ let $I,J$ be the recorded integer codes. Report the middle-heavy pulse **M** when **any** test succeeds. Otherwise report the ends-heavy pulse **E**.

| Test | Integer comparison |
| --- | --- |
| A | $J\ge6398899$ |
| B | $2J\ge I+8903084$ |
| C | $81J\ge70I+278475584$ |

All three fit in unsigned 32-bit arithmetic for valid codes. The decoder has no clock, timestamp or delay input. It expects one of the two allowed shapes. The [C implementation](lamp_decoder.h) also detects codes outside the input width. A physical converter’s calibration, noise and linearity would be separate engineering questions.

## Why the tests work

Use the constants and response pieces of [Hidden Clock](../hidden-clock/engineering.md#model). Let $l,r$ be the exponentials of five times the low and high period. Write $X,Z$ for the M and E clock coordinates, and $u,v$ for their two delay coordinates. Here $N=2^{23}$ and $e=0.053+1/(2N)$. The rounded readings $I/N,J/N$ lie within $e$ of the underlying samples in either direction. This enlarged box is enough for sufficiency.

The first tick falls on the first or middle piece and the second on the middle or last. The smallest possible ideal value is bounded below by $2c(1-L/l)$ because both inputs stay at least $2c$ during the entire sampled part. Upper bounds are the maximum of $2c,3c-p/r,3c-p/a^3,3c-f/r^2$. The third bound is the top of M’s second reading where its two pieces meet. Even after adding the error allowance every value lies strictly between 0 and 1.

For test coefficients $d,n$ let $b'=n/d$. The score $dJ-nI$ deviates from its ideal value by at most $Nd(1+b')e$. The three comparisons were chosen by fitting **simple rational slopes** to the worst cases, with room left over on both sides of each integer cutoff.

### Lower bounds for M

- **A.** If tick two is on the last piece, its reading is $2c+(j-p)u/X^2\ge2c+(j-p)/r^2$.
- **B.** If both ticks are middle, put $b'=1/2$. The ideal second reading minus $b'$ times the first is $3c(1-b')+pu(b'X-1)/X^2$. Since $b'l>1$, use $u\ge X^2/a^3$ to lower-bound it by $3c(1-b')+p(b'l-1)/a^3$.
- **C.** If tick one is first and tick two middle, set $b'=70/81$. The corresponding expression is $3c-2cb'+2cu(b'/X-h/X^2)$. It increases with $X$ because $b'r<2h$. At $X=l$ the coefficient of $u$ is negative. A lower bound therefore comes from $X=l,u=L$, even if one initially enlarges the branch domain.

The three cases cover all M histories. M needs only its own test.

### Upper bounds for E

For fixed $Z$ the first E value is the minimum of two affine functions of $v$. The second is the maximum of two affine functions. Consequently $E_2-b'E_1$ is convex in $v$. Its maximum occurs at 1 or $L$. The pairs to test are

$$
(2c-q/Z,\ 3c-f/Z^2),\qquad (3c-3cL/Z,\ 2c-qL/Z^2).
$$

The derivative signs of the two scores as functions of $Z$ are the signs of $2f-b'qZ$ and $2q-3cb'Z$. For each selected slope both signs are constant over this window. Therefore checking the two clock endpoints for each delay endpoint suffices. E must fail **every** comparison.

Rational outward bounds after allowing the enlarged error give the following conservative integer limits. For M the table uses the floor of a lower bound, which weakens the statement slightly.

| Score | Every E at most | Cutoff | Corresponding M branch at least |
| --- | ---: | ---: | ---: |
| $J$ | 6398897 | 6398899 | 6398900 |
| $2J-I$ | 8902976 | 8903084 | 8903191 |
| $81J-70I$ | 278475576 | 278475584 | 278475592 |

## Why 22 bits and every smaller precision fail

These two fixed examples use actual rounding cells. For M add $(+0.053,-0.053)$ to the two noiseless readings and for E add $(-0.053,+0.053)$. All times are exact decimal inputs.

| Use for | M period | M delay | E period | E delay |
| --- | ---: | ---: | ---: | ---: |
| 0 through 21 | 0.1438844 | 0.07883626462 | 0.1438844 | 0.08 |
| 22 | 0.1438844 | 0.07883623 | 0.14388443 | 0.08 |

For the second pair, after noise and scaling by $2^{22}$ the readings are approximately $(1153925.6627,2716205.3489)$ and $(1153926.3625,2716204.6739)$. Both round to precisely the same pair. Switching to 23 bits on those same histories yields $(2307851,5432411)$ for M and $(2307853,5432409)$ for E. Only C lights for M.

The rational checker tests each coordinate of each noisy history **strictly inside** the open cell $(k-1/2,k+1/2)$ at its own scale. Ties cannot affect the witnesses. All smaller precisions were checked separately because nearest-rounding cells at successive levels need not nest.

| Fractional bits | Shared first code | Shared second code |
| ---: | ---: | ---: |
| 0 | 0 | 1 |
| 1 | 1 | 1 |
| 2 | 1 | 3 |
| 3 | 2 | 5 |
| 4 | 4 | 10 |
| 5 | 9 | 21 |
| 6 | 18 | 41 |
| 7 | 35 | 83 |
| 8 | 70 | 166 |
| 9 | 141 | 332 |
| 10 | 282 | 663 |
| 11 | 563 | 1326 |
| 12 | 1127 | 2653 |
| 13 | 2254 | 5305 |
| 14 | 4508 | 10610 |
| 15 | 9015 | 21220 |
| 16 | 18030 | 42441 |
| 17 | 36060 | 84881 |
| 18 | 72120 | 169763 |
| 19 | 144241 | 339526 |
| 20 | 288481 | 679051 |
| 21 | 576963 | 1358102 |
| 22 | 1153926 | 2716205 |

## Replay and scope

Run <code>python -B check_lamp_codes.py</code> from this directory with [One Clock’s checker](../one-clock/check_one_clock.py) in its sibling folder. To classify an example run <code>python -B check_lamp_codes.py --codes 2307851 5432411</code>. The [C smoke test](vectors.py) provides additional finite examples. The inequalities above cover continuous inputs. No claim of synthesis, minimum circuit area, or measured hardware performance is intended.

## The unequal precision challenge

What if the converter has a **budget across both samples**? Give tick one $b_1$ fractional bits and tick two $b_2$. Same rounding rule, same fixed error and hidden period. Can a different allocation beat 46 bits in total? A positive answer needs a decoder. A lower bound must account for the actual rounding cells.

[Guide and replay](README.md) · [Compare the two clock proofs](../hidden-clock/comparison.md)
