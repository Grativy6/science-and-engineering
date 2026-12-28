# What Has to Stay

## Human notes

A small resident identity can have a replaceable thinking partner. A person should be able to follow what that resident did. This test asks which marks have to remain physically attached to that identity.

**I would keep all seven marks local for this reader.** Five well-placed ones suffice to prevent a second start, even when the card lies about every bit on its side. The extra two give the owner a stronger record and remove an observable connector. In both mapping orders the seven-local implementation used less ordinary logic. Physical storage cost remains unknown.

## A receipt is more than its label

The board can insert a second card with D9 printed on it. The same E4 resident runs again, with a new contact, proposal and human press. A second press is still subject to the one-use G1 grant. On an all-removable bank the reader starts at 44 and starts again at 91. The controller sees the same inputs on both boots. Comparing the label twice would not help.

The [local wiring](local_row.sv) fixes each bit at build time. A protected position has a dedicated write and read path. A card never supplies that bit. A wrong card label blocks access to a split bank. A correct label has no special power. The [test wrapper](anchor_root.py) uses the same [registered reader](edge.md) including the original E4 action, the selected owner and a late stop. It does not identify the physical bank by reading a tag. Fixed wires are the premise.

## Why five works for these words

The release reader expects A = 0001111 or B = 1110001, with the rightmost position common. Each has three private positions. The decision demands an exact observed value. A read may get one protected bit wrong each time. Real local marks can only be set. The detachable side can change arbitrarily.

- Keep three target positions on the chip. An exact observed release implies at least **two real local marks** in those positions. Even a different bad bit after a cold start leaves one visible. The boot checks demand a blank row, so the grant cannot reopen.
- Keep two or fewer on either route. A missed program can be reported as set on every check. After the card swap a different bad read can hide the only remaining local mark until its command is issued again. The same recipient gets the same sequence of observed words. The [measured counterexample](reports.md) is run 747. Its lamp starts twice.
- Both targets need three protected positions and share only one. Five suffice by keeping that common mark and two of each person’s three private ones. There are nine such placements. Across all 128 choices, 17 block a second start for both people.

This minimum assumes the two fixed words and existing exact-blank reader, continuing single-bit corruption and no other permanent evidence. A changed encoding or a different memory contract can change the answer.

## Why the name can disappear

Take the five-position mask 0110111. A loses the first private write. Its true local marks after release are 0000101. B can lose the first private write too, leaving 0100001. A later one-bit error can make either read 0000001. A never-used bank can read 0000001 as well. Both released histories still have enough real marks to prevent reuse.

| Required evidence | Smallest local count for these words |
|---|---:|
| Block a second start | 5 |
| Also name the recipient if a start is independently known | 6 |
| Also distinguish an unused row without relying on the card | 7 |

These are joint requirements. [Enumeration](anchor_bound.py) computes the possible later protected readings from each exact target and from a blank. Each target must tolerate either a hidden failed mark or a prior extra mark, then an independent one-bit observation error. The same bounds hold if only missing writes are considered. The [seven-cell proof](storage.md) also checks sound attribution of earlier approval through incomplete writes. A name on a receipt cannot establish the physical lamp lit.

With five positions, the connector itself reveals the recipient on the good path. At tick 36 the two card strobes are 0001000 and 1000000. With all six private positions on the chip, only the common write at tick 40 is on the card. Equal clean command traces do not establish privacy for other timings, power, failures or the rest of the system.

## Circuit cost and confidence

| Protected positions | Registers | Mapped cells | Library area |
|---|---:|---:|---:|
| 0 | 59 | 822 / 825 | 1141.406 / 1136.618 |
| 4, 5 or 6 tested split | 59 | 829 / 807 | 1153.376 / 1127.308 |
| 7 | 59 | 778 / 777 | 1093.792 / 1095.920 |

Both orders use the same cached research library. The synthesis inputs include the label check, which optimizes away for a sealed row. They exclude the actual set-only cells, macro controls, protected enrollment, power, wiring, driver, oscillator and helper. Small differences across different top modules can arise from remapping. This comparison is within the same wrapper.

[Clocked sweep](anchor_run.py) · [Inductive safety monitor](anchor_proof.py) · [Wire checks and mapped replay](anchor_price.py) · [Output builder](anchor_results.py). The symbolic claim uses sampled digital transitions, truthful exclusion of unsettled writes, one bad protected bit at a time and untrusted detachable contents. The card can still cause a refusal. No weights, models or real devices were accessed.

## Unresolved

The root itself can be removed in a broken fixture. A replacement with a fresh local row, the same D9 and the same owner credentials can use the same apparent grant again. A product needs enrollment and an owner-controlled replacement procedure. An external verifier would need different evidence. Is a cheaper local mark possible if the removable log never participates in permission at all?
