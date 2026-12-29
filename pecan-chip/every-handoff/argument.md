# Every Handoff · why the count disappears

[Try the two speakers](Every-Handoff.html) · [Replay](guide.md)

## Human notes

29 December 2026 · Christopher D. Pang asked Hearthline Engineering whether the full folded catalogue could survive 9,223,372,036,854,775,809 handoffs. Start by allowing the source of **every** mark to change.

## The promise

Two aligned speakers have fixed serials during a reading. Both use the same format and advance even when unselected. At each position the reader gets one complete mark from the corresponding position of one speaker. It gets no source labels. A whole correct word must decode to its serial. Any other allowed reading must either be refused or decode to a speaker who contributed. The reader may start fresh with a different pair on its next reading.

A switch in the gap between samples can happen repeatedly without changing the observed mark. A 25-mark frame has 24 observable boundaries within it, and at most 24 changes of selected input there. A change between frames is also possible. The guarantee concerns names. The receiver cannot count or time unobserved changes.

## Why thirteen

Take a serial s in [0, 2⁶³). Append the parity of its bits to get an even-weight 64-bit word u. The stored tag is u followed by its complement. The 8-bit zero count and 8 seal cells also stay as they were. For the wire, prefix u with one zero. Split the resulting 65 bits into 13 groups of five, most significant first.

Use the field of 32 elements with polynomial x⁵ + x² + 1. Addition is bitwise XOR. Let a be the residue of x. Multiplication by a shifts left and reduces by that polynomial. Iteration visits every nonzero five-bit value exactly once before returning to 1. The small [field check](codebook.py) verifies this directly, which also exhibits an inverse for each nonzero element.

1. Use the 13 marks as the **values** of a polynomial P of degree at most 12 at 1, a, …, a¹². Such a polynomial exists by interpolation. In the interpolation sum the coefficient of value i at position x is the product of (x − xⱼ)/(xᵢ − xⱼ) over j ≠ i.
2. Transmit those values followed by P(a¹³) through P(a²⁴). There are 25 distinct positions.
3. Read the first 13 marks, require the padding bit and even parity, and verify all 12 predictions. Return the 63-bit serial only after the full check and the final status.

**Any 13 positions pin down the whole word.** If two allowed polynomials agree at 13 points, their difference has 13 roots. Each distinct root supplies a different linear factor. A nonzero polynomial of degree at most 12 cannot have that many. The difference vanishes. Thus the original names agree.

One of two speakers must supply at least 13 of 25 marks. If a reading passes, the decoded polynomial agrees with that speaker at those positions. The two polynomials are identical. This holds even when the majority positions are scattered, and the receiver never needs to locate them. A whole valid word passes by construction. The proof covers all 2⁶³ serials with no distribution assumption.

More generally, for at most r fixed sources, agreement on any k positions suffices when there are at least r(k − 1) + 1 positions. If no speaker supplied k marks, the total would be at most r(k − 1). The construction needs enough distinct field points. The two-source design here does **not** claim a three-source guarantee.

## Why the last mark is necessary

Suppose a blind receiver used only 24 five-bit marks. Split every name into two blocks of 12. For each name at least one block must be unique among the names **on its own side**. Otherwise take its first block from a different speaker and its second block from another. Those speakers must be distinct, since together the blocks specify the entire name. With one switch a valid third name would have to be accepted.

At most 32¹² names can have unique left blocks and at most 32¹² can have unique right blocks. Even adding them gives only 2⁶¹, below 2⁶³. Shorter fixed readings can be padded with constant marks and have the same problem. Thus **25 is shortest** for this alphabet and catalogue with no further information. This bound covers nonlinear encoders too. It says nothing about optimum area, bit width or a second channel.

The example at the bench uses Rowan (3,000,000,000,000,000,008), Alder (3,682,844,677,805,682,113) and Birch (3,000,000,000,000,000,001). Rowan matches Birch in positions 1–12, Alder in 13–24. The complete final marks are 11011 and 00010. Birch needs 01011. Either whole mark closes the case by refusal.

- **Split the wires.** Alder's high bit with Rowan's low four make 01011. This creates Birch in the simulated reader. A torn sample violates the sampling contract.
- **Allow a third source.** Serial 7,570,433,154,318,733,254 supplies that whole last mark. Birch appears even though none of the three speakers is Birch. The [example constructor](codebook.py) adds a multiple of a polynomial with the desired roots, then checks packing.
- **Switch silently.** Hazel and Willow agree on positions 7 and 14. Let Willow supply just those two positions. The result is Hazel. An accepted name does not certify that a speaker had exclusive use of the link.

## One more than all the names

The per-reading property composes by induction. Start with no wrong names. Reset the reader at the next frame boundary, verify the received word, and either keep the list unchanged or append a contributor. This preserves the property after any finite number of frames. No handoff counter, globally fresh name or permanent history is required. There is no promise of progress on a continuously mixed link.

For H = 2⁶³ + 1, switching between complete reads takes H + 1 reads, all accepted. For the other extreme, alternate Hazel and Willow on every sampled mark starting with Hazel. H + 1 marks are 368,934,881,474,191,032 groups of 25 plus 10 marks. The full group count is even, so the tail starts with Hazel. Hold Willow through the last 15 places. Each possible full alternating group and the padded tail refuses. That is 368,934,881,474,191,033 refusals. The exact calculation uses two periodic cases and the tail. H individual hardware transitions were never enumerated.

## The clocked circuit

Because Q(x) = P(aⁱx) is still of degree at most 12, the same weights predict the next mark from any run of 13. Oldest first, they are

```
27 1 20 3 8 26 23 12 21 16 20 31 11
```

The [circuit](next_mark.sv) reduces these field operations to five XOR masks. [Verification](verify.py) tests all 65 basis directions against interpolation for all twelve steps. [The independent order checker](all_orders.cpp) instead multiplies out the polynomial ∏(X + aʲ) for j = 0…12. Its coefficients annihilate every sequence of values on consecutive powers, since each monomial gives a geometric sequence with ratio aʲ. Its leading coefficient is 1, so satisfying those checks exactly enforces the extension. The checker updates the linear residual as one source changes between adjacent Gray-code masks. It counts switches in chronological position order, independently of enumeration order.

## Keep a four-bit mark

The separate [software option](codebook.py) uses eight bytes of u as the first eight of 15 evaluations of a degree-at-most-seven polynomial in the field defined by x⁸ + x⁴ + x³ + x² + 1. Each byte with halves h and l is sent as h, l, h XOR l. Two of the three nibbles come from one source. If the triple passes, those two determine the whole byte from that source. At least eight of the resulting 15 bytes then belong to one speaker. Apply the same root argument. Switching inside a byte is allowed. This costs 45 four-bit marks, 13 more than the previous 32, with no claim of optimality. It has no routed hardware result.

## Unresolved

The earlier 32 × 4 mixer admits a wrong name at five switches. Whether a different 32 × 4 encoder can cover this entire catalogue for arbitrary switching stays open here. Phase slips, independent lanes, gaps, overlap, arbitrary fabricated marks and untrusted frame status require different evidence. The reader does not establish physical authorship, count events, or authorize a lamp.
