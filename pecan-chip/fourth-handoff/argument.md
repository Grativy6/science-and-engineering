# Why four handoffs cannot make a third valid name

[Try the relay](Fourth-Handoff.html) · [Five-change example](Fourth-Handoff.html#five)

## The promise

There are two possible speakers. Each has an entire valid transmission ready. At each of 32 positions a selector passes exactly one speaker’s four-bit digit at that position. Either can start. The selector can change speakers at most four times. No digits are added, dropped, shifted or partially selected. The receiver knows the format and the frame boundary. It gets no information identifying speakers or cuts.

The receiver must accept any whole unmixed transmission. For each allowed mix it may reject, or accept a serial that belongs to a speaker who contributed. This is weaker than reconstructing the history. If a switch exchanges identical digits, no receiver looking only at the word can always detect it.

## What changes in the fold

Let u be a 63-bit serial followed by a bit giving even parity over all 64 positions. Keep u and its exact bitwise complement in permanent storage. This is the same catalogue as before, from zero through 9,223,372,036,854,775,807, inclusive.

The first 16 digits on the link are u. The last 16 are the opposite of a mix of u. Each output position i reads input positions i+j modulo 16. The table gives the multiplier at offset j, in hexadecimal.

```text
offset    0 1 2 3 4 5 6 7 8 9 A B C D E F
previous  0 2 0 9 0 9 0 4 9 2 0 1 0 2 0 1
new       1 0 2 0 1 1 0 1 0 9 1 0 1 2 D 1
```

Add by XOR. Multiplication by 2 shifts a digit left one place, keeping the low four bits, and applies XOR 3 if the old high bit was set. The inverse multiplies by 9. Applying that inverse twice multiplies by D. These are linear maps on the four binary lanes. Equivalently they act in the field of polynomials modulo x⁴+x+1. That polynomial has no binary root and is not divisible by the only irreducible binary quadratic, x²+x+1. The [binary expansion](verify.py) multiplies polynomials independently of [the encoder](codebook.py).

The new [circuit](fold_byte.sv) groups like terms. For the first digit, combine digits 0, 4, 5, 7, 10, 12 and 15 directly. Also include twice the sum of digits 2 and 13, the inverse on digit 9 and the inverse twice on digit 14. Repeat at consecutive starting positions. The receiver verifies parity and the entire check half.

## The proof for every serial pair

Fix a speaker schedule and color its first speaker’s positions gold and the rest blue. A valid result has to match the gold source on **every gold position**. If only one serial can fit that much of a transmission, the result must belong to that source. The same is true for blue. Only one side needs to determine the full serial.

Subtract the known constant complement when comparing two possible transmissions. Differences are then linear functions of the input bits. The rank of the rows at one color’s positions counts how many independent constraints those digits impose. When the rank equals the number of input bits, that color determines at most one name. The decoder never needs the coloring. The colors belong to the proof.

For the new rule we allowed even the extra inputs that fail the parity test. The following is the exact finite calculation for 64 freely varying input bits. A full-rank side remains injective when restricted to the 63-bit catalogue.

| Changes | Ordered schedules | Only one side fixes all 64 bits | Both do | Neither does |
|---|---:|---:|---:|---:|
| 0 | 2 | 2 | 0 | 0 |
| 1 | 62 | 60 | 2 | 0 |
| 2 | 930 | 904 | 26 | 0 |
| 3 | 8,990 | 8,588 | 402 | 0 |
| 4 | 62,930 | 60,060 | 2,870 | 0 |
| **Total** | **72,914** | **69,614** | **3,300** | **0** |

Choose the starter and any zero through four of the 31 gaps. This accounts for every schedule exactly once. One verifier enumerates the gaps and eliminates individual binary rows, the [other](verify_digits.cpp) generates speaker orders recursively and works in four-bit units. Multiplying its two ranks by four agrees with the binary ranks on every schedule. The [replay instructions](README.md) cover both. The guarantee follows from these exhaustive finite checks and the preceding argument. It is not inferred from a sample of names.

The viewer uses the actual 63-bit parity subspace for both sets of bars. Its values can differ from those in this stronger 64-bit test. Cedar and Pine at cuts 1, 2, 3 and 18 are the clearest example. Both sides had rank 60 before. Each now has rank 63, and the sources are different. A valid third result cannot agree with both.

## Why a fifth change can fail

A deficient projection has a nonzero input change it cannot see. If both projections are deficient on the actual 63-bit space, choose a target serial. For one speaker, apply a change invisible on gold. For the other, apply a change invisible on blue. Both speakers differ from the target. The two changes must be different too, because a change invisible on all 32 positions would also be invisible on the first half, which contains the whole serial. When the speakers take their turns, the target word reappears.

This is how the [verifier](verify.py) constructs its counterexample. Of 169,911 five-cut patterns up to reversing the speakers, 194 admit at least one such pair. The count concerns patterns with some supporting pair, not the failure rate for a fixed pair. To get a readable example the checker prefers shorter maximum runs, then smaller squared run lengths, then earlier cuts.

Begin with Hazel and switch after **3, 7, 13, 20, 26**. Both sides have rank 60.

| Source | Serial | Mixed transmission |
|---|---:|---|
| Hazel | 3,000,191,143,224,541,992 | `5345A3E5EC580650DF5E196C2FF01276` |
| Willow | 4,519,964,891,252,295,681 | `7D74483DD8A91003B34FE8F31233B3EA` |
| Heard as Birch | 3,000,000,000,000,000,001 | `53444835EC580003B34F196C2F33B3EA` |

Thus four is the exact boundary for **this** row. We have no general upper bound ruling out a different five-handoff design.

## Overlap still needs a listener

If two isolated replies are combined by AND in a simulation, sixteen 5s followed by sixteen Ds and sixteen 4s followed by sixteen 8s give the second word. Both check frames are valid. The new receiver accepts, but the independent observer at the first socket detects a disagreement. The proof does not cover such a sample. A fixed public label cannot certify physical identity, consent, or who was present.
