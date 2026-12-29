# Which point saw the wire?

[Open The Far End](The-Far-End.html) · [Reproduce the checks](guide.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering to move a hidden crossing beyond the last switch. The earlier switch remains intact. This study varies the information available at the receiving end.

## The fault and the observation

The last switch sees two isolated ports, A and B. Each carries one fixed folded name during a read. The effective local choices have to agree across all five data lanes. At a given tick the switch either selects an entire port or emits the internal refusal byte 0x7F. The selected port may change at the next tick.

After this switch the fixture can replace any subset of five data conductors with signals from the other port. The final comparisons use the exact sample presented to the decoder. The enhanced receivers have a protected reference to the original launch value. The level receiver also knows the intended local port. The hidden fault mask goes only to the fixture. The display separates the wires so a person can see both histories.

A real implementation has to preserve the reference independently through sampling. Using the already mixed cable as its own reference supplies no new evidence. The three status bits are checked as digital values. A swap between equal status values is outside the source-label claim.

## A value check

The plain comparison delivers the sampled byte if it matches the intended one. A mismatch delivers 0x7F. If X and Y are the five data bits on the chosen and other port and M indicates the substituted lanes, the difference between launch and arrival is

```
(X XOR Y) AND M
```

Every nonzero difference is caught. A substitution restricted to positions where X equals Y has zero difference.

On the last mark of the original false-name example the switch chooses Rowan’s 11011. Replacing the high wire with Alder’s zero gives Birch’s 01011. Wires 1 and 2 already agree. Masks 10000, 10010, 10100 and 10110 all produce false Birch at the earlier reader. All four are refused by the comparison. The previous 24 marks happen to match Birch exactly.

## A test that travels along the wire

The clock already reserves seven zero slots between the final data mark and ready. On those seven ticks only, the two driver adapters XOR a fixed pattern into the five data bits before selection. The listener undoes the expected pattern on its one delivered sample and compares against the original byte. The original receiver still requires zero in those slots. XOR also preserves any invalid source value through a fault-free round trip.

Number the physical lanes 0 to 4, starting at the low bit. At test step t from 1 to 7, A on lane j transmits the parity of (j+1) AND t. B transmits its complement.

| Wire | Port A | Port B |
|---:|:---:|:---:|
| 0 | 1010101 | 0101010 |
| 1 | 0110011 | 1001100 |
| 2 | 1100110 | 0011100 |
| 3 | 0001111 | 1110000 |
| 4 | 1011010 | 0100101 |

For any single test tick the two values on the same wire are opposites. A crossing to the other port on that wire at even one **test** sample is enough to refuse. Legitimate whole-port handoffs are allowed because the receiving end uses the actual selected side each tick.

For a fixed selection and fixed wrong wire, two distinct lane numbers differ by a nonzero three-bit vector. Its parity against all eight possible inputs equals one exactly four times. Pair inputs by flipping a coordinate selected by that vector. One member of each pair gives one. Omitting input zero leaves all four ones. Consequently two different lanes on the same side differ on four tests, two different lanes on opposite sides differ on three, and opposite sides of one lane differ on seven. A constant zero or one differs from each signature in at least three positions. Of the 66 pairs including constants, 30 have distance three, 30 distance four and six distance seven.

This guarantees at least one visible mismatch even if two of the distinguishing samples are hidden. The implemented receiver refuses on the first observed discrepancy. It has no repair or missing-sample protocol. For ten binary signatures of length seven the minimum distance of three is optimal. Each column separates at most five times five pairs. Seven columns separate at most 175 pair-instances. Minimum distance four would require 45 times four, or 180.

A splice present only at the last payload sample, or arriving at ready after the test, can preserve the exact values. The seven ticks cannot reconstruct a change that left no evidence. The same timing is used throughout, so an older unmodified receiver will object to the new test signals.

## Port and value in one sample

The four-level model assigns a level to **one conductor**, before any substitution. It does not send a separate port label wire for the fixture to preserve. The receiver digitizes one arriving level per lane. Code numbers are hypothetical, uncalibrated sensor readings.

| Port | Bit | Center | Accepted integer samples |
|---|---:|---:|---:|
| A | 0 | 4 | 2–6 |
| A | 1 | 12 | 10–14 |
| B | 0 | 20 | 18–22 |
| B | 1 | 28 | 26–30 |

All remaining readings refuse. For each data lane the receiver requires the window matching its intended side and bit. It also checks the sampled status. Thus under an absolute error bound of two codes, an intact sample matches and a substitution from the other labeled port must disagree, including the equal-bit case. The test applies to every tick, including ready. The model does not rely on knowing when the substitution happened.

Outside the bound a three-code shift can already cause refusal. An adjacent center is eight codes away. Six codes can move a sample into an adjacent window. This is a statement about integer codes and the chosen windows. A voltage, noise or clock margin requires hardware measurements. A same-port, same-bit reroute can preserve the level exactly.

## The last chance to refuse

All options keep the original reader. A fault becomes 0x7F internally. Payload accepts only 0 through 31, the seven quiet slots require zero and the last slot requires 0x20. An invalid sample sets a sticky failure. On the last edge the failure and completion registers settle together, so an invalid final sample cannot release a serial. Clear run between frames. A name by itself never grants permission.

## Unresolved

Compare an intact wire carrying A’s zero at code 4 with a crossing from B’s zero at 20 for which the sensor also reports 4. Hold every other observation, including reference, status and timing, equal. Every deterministic receiver sees the same sequence. A randomized receiver would have the same distribution of decisions. No rule can both accept that clean read and guarantee refusal of its indistinguishable twin. The exact-copy control explicitly steps outside the bounded sensor model. It makes this limit testable.

The model assumes distinct physical port labels established before the crossing, an aligned trusted phase and reference, and one settled sample used at the point of consumption. Changes between samples, a compromised reference, another change after this observation, physical sender authentication, and analog feasibility remain outside the proof.
