# The Fourth Handoff

[**Move the cuts**](Fourth-Handoff.html) · [The fifth change](Fourth-Handoff.html#five) · [Proof](argument.md) · [Source kit](Fourth-Handoff-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang requested the four-handoff experiment and its release. Hearthline Engineering built it after [The Third Handoff](../third-handoff/README.md).

[Download the standalone viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/fourth-handoff/Fourth-Handoff.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/fourth-handoff/Fourth-Handoff-Source.zip). Links to neighboring experiments work inside the collection.

**All 9,223,372,036,854,775,808 serials still fit.** Keep the 128-bit stored fold and the 32-digit schedule. Replace the nine-position wire mixer with the eleven-position rule on both ends. With exactly one of two sources contributing each synchronized digit, up to four handoffs cannot produce an accepted third name. The receiver may reject or return a contributor. A valid result alone cannot establish whether someone else participated.

## Try three cases

- **Cedar + Pine** switches after digits 1, 2, 3 and 18. The earlier reader accepts Maple, serial 3,000,000,000,000,000,000. The new one refuses. The earlier positions fix only 60 of 63 serial bits per side. Now either color fixes the whole serial.
- **Valid handoff** shows why we distinguish catching a third name from catching every switch. Pine supplies two digits that match Cedar. The result still belongs to Cedar.
- **Five changes** switches after digits 3, 7, 13, 20 and 26. Hazel and Willow can make the new reader accept Birch. This demonstrates the boundary for this particular design.

## What is proved and what ran

[Two independent calculations](argument.md) cover every cut and either starter through four handoffs. The wider rank test even lets the parity bit vary freely. The receiver never sees the cuts.

| Question | Result |
|---|---:|
| Ordered schedules with up to four handoffs | 72,914 |
| Vulnerable schedules across the catalogue, earlier mixer | 326 |
| Vulnerable schedules across the catalogue, new mixer | 0 |
| Cedar and Pine, earlier third-name outcomes at exactly four changes | 4 |
| Cedar and Pine, new third-name outcomes at exactly four changes | 0 |

The routed sender and separately mapped receiver replayed all 72,914 orders for Cedar and Pine and one five-change counterexample. Of the 62,930 exactly-four schedules, six still returned a speaker’s own serial and 62,924 were rejected. The full-catalogue result follows from the rank checks and the argument. The simulation samples particular pairs.

## What the chip pays

The new sender still has 213 flip-flops and finishes readout at tick 176. The hardware reuses the existing two rotating half-registers and parity check. Only the mix in [fold_byte.sv](fold_byte.sv) changed. The 1×2 run uses 11,466.00 µm² of digital cells and the previous 9,188.81 µm² modeled memory window. Combined occupancy is 60.30%, just above the 60% planning mark. This is one layout result. No smaller footprint is claimed.

The separate receiver maps to 338 cells, including 71 flip-flops. The fixture rejected the earlier false name without hearing who was speaking. All 153,466 earlier samples from the owner, lamp, grant and receipt experiments still matched after startup. The check digits on the link are different, so existing devices and readers would need coordinated support for the new format.

Run `python3 -B replay.py` with Python 3.11 or later to check the evidence. Add `--all` for the fresh symbolic and gate replays with g++, Icarus, vvp, Yosys and berkeley-abc.

[Source replay instructions](guide.md) · [Evidence and limits](records/README.md) · [Digital routing](tall/layout.def.gz)

## Unresolved

Simultaneous replies, gaps, clock skew, protocol mismatches and physical authentication are outside the single-speaker claim. Keep the earlier disagreement listener for overlaps. The memory is still modeled. No fabrication order was made. Is there a five-change rule with the same 63-bit catalogue?
