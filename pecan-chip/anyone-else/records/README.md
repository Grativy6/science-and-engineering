# Anyone Else? · observations

[Lab](../README.md) · [Evidence map](MAP.md)

## Human notes

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering tested an independent reader on a simulated shared name display. The fixed and adaptive questions were inspired by Peachédex #123, Before One. #197 asks whether a single supplier can witness the entire bill. The handoff is the analogous question for a name.

## What the tests cover

- [Original simulated rows](../otp.hex) supply Amber and Blue. The eight-chip fixture uses the original behavioral OTP, one genuine simulated die per specimen. All eight boot from distinct model instances under one clock. The two shown sources are selected at the observer, after the digital outputs. Each scene has 32 sample edges. A change of participation in this model is a change of which copy the fixture selects.
- Four implementations reproduce the same 80 [word and observer records](samples.txt). They are original RTL with new listener RTL, the 1×1 and 1×2 saved controller gates with listener RTL, and 1×1 controller gates with a newly mapped listener fixture. A frame ending in 1001000 means ordinary-looking bytes, failed balance and address rule, witnessed disagreement, unchanged attendance and neither single-name decision. The bit order is ordinary, balanced, legal, disagreement, participation change, agreement alone, agreement with stable participation. LAST samples immediately before digit 32.
- [The comparison](flips.txt) tries all 128 single changes and all 8,128 distinct two-position changes to Fern through the source and mapped monitor. Of these pairs, 4,096 trade a one and a zero. They pass the old count and fail the new address rule. Changing four bits in the last digit is deliberately accepted. The earlier OTP reader itself was never changed.
- [Counting](counts.json) compares the closed expression and an independent subset recurrence, tests rank and unrank, checks 64,516 ordered pairs of 8-bit earlier-format words and all 16,383 nonempty groups of a 14-name miniature. The [folded test](relay-check.txt) counts both possible starters and all positions for zero through three changes for the chosen pair. For three changes, 450 of 8,990 schedules give a third valid name. These counts describe the example. They are not population probabilities. A subset of 36 folded schedules was run through source and 1×1 controller plus observer gates. Decoding the fold is a separate receiving-side calculation.
- [Frame result](formal.txt) is a Yosys SAT comparison over clear, 32 samples and the resulting state. Source digits and participation bits vary freely. It checks ordinary-word detection, change of participants, disagreement and the two feedback decisions against a reference using first participation and direct equality. Four witnesses exercise a single responder, a handoff, final-digit disagreement and silence. It does not prove the arithmetic of the address filter. [Fold result](seam.txt) is a separate combinational proof over all two-source complemented words and all whole-digit selections. It excludes a third complemented word through two changes, then requires a three-change example satisfying parity.
- [SKY130 mapping](mapping.json) uses the earlier HD library and mapper. Counts exclude feedback wires, source chips, loading, placement, clocking, resets outside the modules, control of the sample window and downstream decisions. The [successful build](build2.log) and repeated replay agree.

## Unresolved

No physical data line is modeled. The observers require separate, trustworthy participation signals and power throughout a sample window. A dark bit cannot by itself identify a missing device. Multiple copies of one label still look like one distinct name. The papers' original claims and the assumptions of this fixture have different scopes.
