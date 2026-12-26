# The journal inside PECAN

[Race viewer](One-Blink-Between-Two.html) · [Python](journal.py) · [RTL](one_journal.sv) · [Checks](MAP.md#checks)

## What lives where

~~~text
Cinder at left  ─┐   evidence      verified history     ┌── one private ledger
                 ├──► checker ──────── slot + OK ──────►│
Cinder at right ─┘   two lanes                          │   serialized owner
                                  human panel / STOP ──►│
                                  approved update ─────►│
                                                       └── one lamp route
~~~

The trusted checker verifies the signed records, matching launch, request, ticket and exact action before asserting each request strobe. [The previous verifier](../still-cinder/port.py) checks this for each source. The new [roster](roster.svh) is generated from those nine enrolled records, including their exact parent relationships. It is fixed for the life of the journal. A host-controlled ID or OK pin would invalidate the design. The compiler receives neither private keys nor signing capability.

The full-ID build compares all 256 bits of each supplied stamp-body ID against the roster after verification. The compact build receives a four-bit index on a protected internal connection instead. Only 0 through 8 are legal. Assigning a slot requires the full verification. Truncating the hash would be a different scheme. The second build moves the lookup outside the measured logic. Its control block looks smaller because it does less.

The model binds the **current history**, not a privileged physical copy of it. If both ports offer the same genuine record, the gate has no basis to infer an original. It gives the left one priority on an exact tie. A sole matching right request beats a mismatched left request. A repeated simultaneous tie always favors the left. No fairness property is asserted.

## Five logical bits

Assign the records Start, A, B, AA, AB, BA, AAA, ABA and BAA the integers 0 through 8, in that order. Use

**code = 3 × index + state**, where empty is 0, ready is 1 and spent is 2.

| History | Empty | Ready | Spent |
| --- | ---: | ---: | ---: |
| AB | 12 | 13 | 14 |
| BA | 15 | 16 | 17 |

All 27 combinations can be reached and must be distinguishable by the journal reader. Four bits would give only 16 answers. Five carry all 27. This is a logical state lower bound given the fixed roster and this reporting contract. The encoded state is separate from its physical storage and trusted inputs.

To unpack a code x = 3h + s, write 11x = 32h + h + 11s. Since 0 ≤ h ≤ 8 and 0 ≤ s ≤ 2, the last two terms sum to at most 30. Thus h equals the integer part of 11x/32. The low two bits of x + h give s because x + h = 4h + s. The RTL uses shifts and additions. It checks that x is at most 26 before using the result. Under the same Yosys settings this took the compact atomic design from 842 generic cells to 429.

## Who may write

All ports meet a single arbiter. Each valid strobe refers to the checked message at its acceptance edge. New transactions are accepted only while idle. A busy source must retry or hold its qualified offer through a future idle edge. The panel supplies independently qualified, history-bound grant events. The host has no confirm, reset or raw storage port.

| Priority | Condition | Durable target | Can this action start the lamp? |
| --- | --- | --- | --- |
| 1 | Maintained STOP while ready | Same record, spent | Never |
| 2 | Verified immediate child of the current record | Child, empty | Never |
| 3 | Human grant for the current empty record | Same record, ready | Never |
| 4 | At least one matching request while ready | Same record, spent | Only the selected lane, after verification |

A higher-priority **eligible** action wins. STOP blocks all new uses even when no retirement write is needed. STOP is an external maintained clamp. It persists through outages and stays engaged through acknowledgement. If asserted during an in-progress operation, the operation may finish. The clamp prevents a start. A surviving ready state is retired before the controller acknowledges STOP. An already emitted start cannot be undone. The grant and the request are never accepted together as one action.

A new learning record has no grant. An old one cannot be reselected because only a direct child is admissible, and no edge leads back. A consumed record cannot be granted again in this finite experiment. This matches the previous [SQLite exercise](../still-cinder/design.md). Replacing the roster, reusing identifiers or rolling back the root would require a separate protocol.

## Storage options

The [compact chip wrapper](pecan_owner.sv) connects the controller to an internal storage interface. The ordinary synthesis boundary leaves the vendor memory macro as a black box. The digital fixture supplies a factory image once and preserves it across resets. The [cut fixture](journal_tb.sv) separately enumerates interruption outcomes. No ordinary reset reloads the factory image.

### A single protected word

This version requires one 16-bit write that returns the entire previous word or the entire new word after a cut. The upper bits are zero. Completion must mean durable, and a mismatch on readback holds the controller dark. A single qualifying word fits this experiment. [TI’s MSP FRAM utilities](https://www.ti.com/tool/MSP-FRAM-UTILITIES) describe the 16-bit write guarantee underlying their storage library. That makes an embedded FRAM word a candidate to investigate. A specific memory, controller, access width, bus, alignment, power-fail behavior and protection configuration would still have to satisfy this contract.

### Two banks and a selector

Allow the one actively written byte to settle on **any** value after power loss. Other bytes stay unchanged. Start with A = 00, B = FF, S = FF. S = 00 selects B. Every other value selects A.

1. Write the entire target record into the inactive byte. The selected record is still current.
2. Read back the staged byte and confirm that the prior record is still selected.
3. Program S to 00 to select B or FF to select A. Either selector endpoint names a complete record, including after an interruption.
4. Verify the selector and selected record. Only a still-live successful claim can deliver the single registered start. Boot has no path from a stored spent state to that pulse.

These assumptions exclude writes that corrupt unrelated bytes, false completion, later rollback, common erase of both records, a host-accessible programming path or continuing writes after recovery begins. An invalid selected record holds dark. Valid-looking corruption outside these contracts can still be unsafe. An in-place write of AB ready (13) to AB spent (14) might tear to BA ready (16), which grants a different history. A range check cannot detect that error.

### Why three independent tearable locations

Under the same strict endpoint-only recovery requirement as [The Handoff](../../graphene-reactor/the-handoff/handoff.md), two byte locations are insufficient. Recovery must name the old or intended new logical state using only the image, with no third answer, repair or external state. Writes are serialized and one interrupted byte can take any value. Consider an uninterrupted path through Start, A, AB, with a fresh grant at each of the three histories.

View all two-byte images as a square. Changing one byte exposes its entire row or column to interruption. The three grant transitions connect disjoint pairs of logical states. Each must include a line on which the decoded state changes, with every image decoding to one of that transition’s two states. Lines for disjoint pairs cannot cross. Therefore all three chosen lines are parallel. Every perpendicular line now contains at least three labels. No two-endpoint operation can use a perpendicular line. Remaining confined to one parallel line cannot realize the path. The double-bank construction attains three locations. This is a count of independently tearable locations under a specific recovery contract. It gives no lower bound of 24 bits under other memory semantics.

## Why retries cannot spend the same grant twice

Fix one selected history. A grant moves its state from empty to ready. A claim can produce a start only after the state has become durably spent and a single live winning lane still exists. A reset destroys that lane. If the old ready record survives a cut, the controller could not have emitted a start for that claim. If the new spent record survives, every retry is denied. Future histories begin empty and cannot revisit the earlier one. Induction over completed steps and cut endpoints proves at most one start per grant even with arbitrarily many retries inside this model.

Consider a cut immediately before emission and one immediately after it. In both cases the durable image can be AB spent. The test observer has seen zero starts in the first history and one in the second. An automatic retry that guarantees a start in the first case would duplicate it in the second. The controller makes no such retry. [The Witness](../the-witness/README.md) studies what a separate observation could add.

## Two isolated owners

Give two independent copies of a gate an identical ready permission. Each sees the same inputs it would see if it were the sole owner and the other were silent. A local policy that always fulfills a valid lone request will therefore spend both copies in the separated execution. Copying a valid signed history cannot serve as an exclusive ownership transfer.

The [owner test](owner_tb.sv) measured both controller starts and the rising edges on an ideal output asserted by either split gate. Simultaneous starts produced one overlapping edge. With fresh permission at ABA, staggered requests and a reboot between them, the split output rose twice. The single shared gate started once in each experiment.

## Unresolved

An actual board must establish power supervision, durable completion and write isolation, the qualification boundary, slot provisioning, a single physical lamp path and trustworthy protection against cloning or rollback of the selected journal. This model covers none of those physical guarantees by measurement.
