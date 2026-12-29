# Why a third speaker cannot appear through three handoffs

[Experiment](Third-Handoff.html) · [Design and checks](README.md)

## Exactly what is promised

Fix a format and two stored serials. Both sources have a complete transmission ready. At each of 32 positions a selector passes exactly one source’s corresponding four-bit digit. The first speaker is free. A handoff changes the selected speaker between adjacent positions. There are no overlaps, missing samples, shifted indices or other alterations. The decoder sees only the resulting word.

We require the decoder to accept every unmixed transmission. Through three handoffs every accepted result must name a contributor. The decoder may reject an invalid mix. This property does not tell the reader whether a handoff happened or recover both serials.

## A limitation of the original fold

Write an old word as X, Y, opposite X, opposite Y in groups of eight hex digits. Suppose XY is a valid upper half. If another permitted half has its X and a different Y, and a third has its Y and a different X, those other two can print the complete XY word. Take eight digits apiece, twice around. This uses exactly three changes.

Consequently every retained half needs either a unique X or a unique Y. Charge the name to one unique block and its side. This injects the names into two sets of 2³² possibilities, giving an upper bound of 2³³ = 8,589,934,592. This bound alone is enough to rule out a few quintillion. It need not be sharp. Keeping the original printed fold and carefully omitting some names cannot meet the request.

## Change the spoken check half

Let u be the serial’s 63 bits followed by an even-parity bit. Keep u and its exact 64-bit opposite on the die. Keep the row check and seal. Only the format transmitted after validation changes. The outgoing first 16 digits are still u. For the final 16 send the bitwise complement of the following linear mix.

Read digits from the left, with indices modulo 16. For output position i use this coefficient row starting at input i.

```
offset    0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
factor    0  2  0  9  0  9  0  4  9  2  0  1  0  2  0  1
```

A digit is four binary lanes, interpreted as the coefficients of a polynomial from the low bit upward. Add by XOR. Multiply by 2 with a four-bit left shift, XORing 3 if the high bit fell off. That implements reduction by x⁴ + x + 1. Factor 4 repeats this operation, and factor 9 undoes it. The degree-four polynomial has no binary root and is not divisible by x²+x+1, the only irreducible quadratic over the two-element field. This defines the field of 16 elements. The binary proof needs only linearity of these operations. [Encoder](codebook.py) · [Two-digit circuit](fold_byte.sv)

## The finite proof

Fix the speaker positions S and their complement T. Project a full valid transmission onto S. If this projection is injective, the digits in S uniquely determine their source. Any accepted transmission matching those same digits must therefore be the first speaker’s own. The same reasoning works for T. It is enough for **one side** to determine the full name. The reader itself need not know the split.

Remove the known constant complement when comparing two transmissions. The remaining map is linear. For a k-bit input, the projection is injective exactly when its binary matrix has rank k. The [Python checker](verify.py) uses 64 arbitrary input bits for the new rule, even including halves that fail parity. It expands each output bit into its contributing input bits and eliminates binary rows. The [C++ checker](verify_digits.cpp) independently works on 16 digits and generates every starting order recursively. The two answers match for each side of all 9,984 schedules, with a factor of four for the units.

| Changes | Ordered schedules | Exactly one side fixes 64 bits | Both sides do | Neither does |
|---:|---:|---:|---:|---:|
| 0 | 2 | 2 | 0 | 0 |
| 1 | 62 | 60 | 2 | 0 |
| 2 | 930 | 916 | 14 | 0 |
| 3 | 8,990 | 8,612 | 378 | 0 |

The total is twice the sum of the first four binomial coefficients in row 31, because a schedule chooses a starter and up to three of the 31 gaps. The two full-rank tests cover every assignment on every such schedule. There is no need to enumerate pairs of serials. The actual parity-constrained set has **2⁶³** members. The bars in the viewer show ranks for those 63 independent bits.

Conversely, for this affine format, if both sides have deficient rank on the actual 63-bit domain, take a nonzero invisible change for each side. Add one change to any target serial to obtain the first source, and the other to obtain the second. They are distinct because a change invisible on both sides would be invisible in the whole systematic first half. This manufactures that target as a third name. It also explains why the original fold has 4,510 vulnerable three-change schedules across all possible pairs. Maple and Ash alone account for 450 failures in the earlier example.

## The fourth handoff

Start with Cedar and change speakers after digits **1, 2, 3 and 18**. Each side determines only 60 of the 63 independent bits. The inputs and output are below.

| Speaker | Serial | Outgoing word |
|---|---:|---|
| Cedar | 3,216,499,925,585,494,825 | `59469B47F9300653E5655C4EFE4433E8` |
| Pine | 4,155,173,304,420,532,224 | `73544835EC580000C9605C4BE4D13BE5` |
| Reader hears Maple | 3,000,000,000,000,000,000 | `53444835EC580000C9655C4EFE4433E8` |

This is an actual failing attempt at extending the new promise by one change. It establishes a boundary of this particular format. It does not exclude a different one.

## The cost of the new promise

The mixed signal can have a different number of lit positions. Maple’s stored word has 64 ones and its transmission has 53. Do not silently feed the new signal to the old constant-weight test. For an overlapping AND on the isolated digital fixture, a word of sixteen 3s then sixteen Ds and a word of sixteen 1s then sixteen 0s combine to the second word. The receiver accepts. The earlier independent listener detects the disagreement. The new rule requires agreed framing and format, single-source selection and the existing separate ownership checks. No identity check by itself grants permission.
