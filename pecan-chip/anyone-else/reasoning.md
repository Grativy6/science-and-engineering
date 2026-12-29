# Who was here for the whole name?

[Try the experiment](Anyone-Else.html) · [Kit guide](guide.md)

## First try it with a pencil

One chip writes C, the other 4. In binary they send 1100 and 0100. At an imagined desk where each zero wins, the result is 0100. These are the first digits of Amber and Blue from One Mask. The other 31 digits match exactly. Blue alone and both together supply an identical public word.

All the arguments below concern isolated copies of digital outputs combined by logic. We assume exact, synchronized sampling. Nothing here recommends connecting physical output drivers together. A name is a public label. Two devices holding a copy of one label can answer like one device.

## A last question for old names

For a fixed set of speakers, write x for the bitwise AND of their complete words. Every speaker compares what it said against x as the digits arrive. Light a single objection lamp if anyone experienced any difference.

If the lamp stays dark, every participant sent x. Conversely, if everyone sent x, the lamp stays dark. With no speakers the desk reads all ones, a reserved word. All zeros is also reserved. This gives a test for **one distinct name** in a fixed, nonempty group. It works without knowing the other speakers' words.

This is the question from Peachédex #123 in physical terms. The old panel asks whether anything is present outside the apparent site. Here each participant checks its own answer against the result. The final lamp combines those local replies. It costs a return observation for each contributing port and an independent way to combine the objections. The common word by itself cannot give this answer.

In the fixture the witnesses latch disagreement on each of 32 edges. The final nibble is stable after boot tick 175. The last sample is taken at tick 176, and only after that edge is the result valid. The final-digit example would pass one edge early. There is no claim about real bus settling or an additional clock budget.

## A factory that can plan ahead

Regard the positions carrying ones as a set. The common word shows their intersection. No two legal sets may contain one another if the receiver is to recognize every singleton and reject all mixtures of distinct names from just that word. Otherwise the smaller set alone prints the same thing as the pair. Conversely, if the intersection is itself a legal name, it is contained in every contributor, so incomparability makes them all identical.

This is the fixed-panel argument in #123, with intersection in place of union. Give every name exactly 64 ones. Now a second distinct, simultaneous name necessarily lowers the count. There are C(128,64) such names. This uses only a fraction of the old ID space. The new format is an option for future assignments, never a reinterpretation of old ones.

### Where the lights are

Count 64 alone accepts the old kind of paired error. We added a second rule. Write every lit position as a seven-bit address from 0 to 127. Require even parity in each address column. Equivalently the XOR of the lit addresses must be zero.

A one-for-one exchange from position i to a different position j changes the column check by i XOR j, which cannot be zero. Any other change of just two positions alters the count. Single changes do too. The test can detect these changes without recovering the original. It does not prevent the error or tell us who caused it.

Two distinct legal names therefore differ at four or more positions. Having the same weight, each loses at least two ones in their intersection. Any larger mixture containing them has at most 62 ones. Even restoring one lost bit cannot bring the count back to 64. The last digit of Fern is 6. Changing it to 9 exchanges two pairs at once and produces another valid example, Iris. The fixture demonstrates this limit.

### Number of assignments

There are 128 binary masks on seven address columns. For a fixed set of 64 positions, add +1 for each mask whose selected columns have even combined parity and −1 for odd. When all seven column checks are zero the sum is 128. Otherwise toggling any failed column pairs every +1 with a −1.

Sum in the other order. The zero mask contributes C(128,64). Each nonzero mask divides the 128 addresses evenly into 64 plus and 64 minus addresses. Its contribution at weight 64 is the coefficient of x⁶⁴ in (1+x)⁶⁴(1−x)⁶⁴ = (1−x²)⁶⁴, which is C(64,32). Hence the exact number of acceptable names is

**[C(128,64) + 127 C(64,32)] / 128 = 187,118,328,452,563,149,209,991,044,344,449,606.**

[The allocator](labels.py) independently counts by including or skipping each address. It gives an index in numerical order for registration. It does not reserve serials globally. We make no optimality claim for this extra protection.

## Half each

Iris and Rowan differ from Fern in opposite parts of the word. Iris changes only digit 32. Rowan changes only digit 3. Give Iris digits 1 through k and Rowan the rest. For **3 ≤ k ≤ 31** neither changed digit is heard. All 29 such cuts produce the whole legal name Fern. That chip was never connected to either contributing port.

Each observer heard its own contribution perfectly. The extra test is to keep a witness at each port for the entire frame. It remembers having seen speech, silence and disagreement. If any port saw both speech and silence, the fixed-roster premise failed. A shared hold signal can include that objection. It reports a change, not the number of changes. The diagram shows the actual schedule because the experimenter set it.

The result assumes an observer can tell a connected contributor from an idle position, even when a data digit is F. An unplugged sender cannot be relied on to remember or report its own departure. If all that survives is the combined word, the false Fern and the real Fern are indistinguishable.

## A fold that works through two changes

Keep 63 freely assigned bits and append a parity bit to give a 64-bit half with even weight. Write the complement of that half as the other 64 bits. There are exactly **2⁶³ = 9,223,372,036,854,775,808** assignments.

Every pair of opposite positions contains exactly one light. The lower six address columns each see 32 lights. The highest column sees the number of ones in the first half, which is even. So the folded names already satisfy the two earlier rules. The extra check that opposite positions disagree is made at the receiving desk. It uses the assembled word in the viewer, outside the measured streaming logic.

Assume precisely two possible sources and one speaking at each whole digit. Mark the 32 positions around a circle. With at most two changes along the straight printed line, the circular sequence has at most two runs. Some source therefore covers at least 16 consecutive circular positions. Those 16 contain one member of every opposite pair. A valid folded output is completely determined by them. It equals that source’s word. The other source might still have participated.

Three changes allow alternating groups of eight. Maple, Ash, Maple, Ash take identical positions in the two halves. The combined word preserves all opposite pairs. In our example it also passes parity and decodes to the next ordinal after Maple’s, **3,000,000,000,000,000,001**. Neither of them owns it.

[The symbolic test](seam.sv) lets both halves and all 32 speaker choices vary. It establishes the two-change claim even without using the parity restriction, then asks for a three-change witness with even parity. This is a result for the specified frame, two speakers and whole-digit selection. At arbitrary timing, with extra speakers or if an observer goes away, the promises must be examined afresh.
