# Same past, different ending

[Bench](README.md) · [Implementation](slot.sv) · [Experiment record](reports.md)

## Chris’s backtracking prediction

Give an observer the complete list H of all earlier collected receipts. Start three otherwise identical turns on the same saved word. At the decision rise let one observe withdrawal, one release data and one lose the owner's live authorization. Stall the signature until the same clock edge. Cut both supplies with no new bit durable. In each case the surviving input is (H, FF, 00).

Every deterministic decoder sees the same input three times. It can give one answer, so it cannot identify all three events. Randomness cannot make identification certain either. H can be any shared reachable prefix from which those choices remain possible. Longer histories help when they constrain the possible next event. In this experiment they all end just before the choice. An independent record of this turn, such as a captured data strobe, would change the information available. Even a data strobe alone would leave the two quiet histories to distinguish.

The compiled [history driver](history.cpp) uses zero, one, four and sixteen prior receipts. The extra archive exists only in the test harness. Each run uses the same elapsed cut time, two rises after the last decision, and compares seven subsequent readings of W, A, command and reason. The observer does not receive the final stimulus, the on-chip volatile cause, the external wire at the moment of release or any other witness. The code also repeats each trio after writing the lower half of A.

## How one mark carries more than yes or no

There are four possible columns in each half. Which column changed tells us the label. This is one **set** bit among several possible positions. A single fixed binary flag cannot encode four alternatives.

For a blank byte, if every single surviving intended mark must identify its label, two labels cannot share a marked position. Otherwise a tear leaving only the shared bit produces a collision. Giving every label a mark in either half requires at least two disjoint positions per label. Four labels fill all eight positions. This bound concerns this zero-start, monotone code and one-mark guarantee.

A binary tag such as 03 can be reduced to 01 by a partial write. If 01 already means something else, the reader could certify a false reason. Here 44 can become 04, 40, 44 or 00. Each nonempty subset names the same column. A second interrupted repair can only retain that column or complete the pair. The [SAT check](proof.sv) varies the original label, installed bits, repair mask and erase mask. It checks the actual [receipt logic](receipt.sv) with arbitrary volatile state for nonempty evidence. Its negative control intentionally ignores the remaining mark.

Writing the low or high four bits always deposits one intended mark. For arbitrary four-position writes, 15 of the 70 subsets exclude both marks because four positions can be chosen from the other six. Over all 256 masks, 64 deposit neither intended mark, 128 deposit one and 64 deposit both. There is no assumption that masks are equally probable on a physical device.

## Order and authority

1. The [generator](integrate_reason.py) builds each real two-edge Last Call reader with the Until Heard sender. It adds a withdrawal observation to the original mailbox, a one-bit local tap on the reader’s SCAN data decision and the new [slot](slot.sv) in scratch. The reader accepts no writes or migration requests. The source still writes W before the turn can start.
2. The private observation distinguishes the source’s stop input from a completed deadline. A source veto sampled at the final decision blocks the word and wins. Once a decision has occurred, a later withdrawal cannot change a released word into a stop. A policy refusal or silent expiry produces 44. The tag describes the observed closure path, not the user's mental intent.
3. After observing a quiet, reset reader, PECAN writes the two matching marks. With nonempty A, durable evidence has priority over volatile state on every retry. With nonzero W and no mark on reboot, the volatile reason resets to 88. This includes a torn reservation before admission. It does not infer a specific cause or even that the attempt launched.
4. The old controller sees only empty, incomplete and complete. Only a complete matching pair can mean a full ACK. Multiple columns cause quarantine and suppress grant, issue, collection and writes. Quarantine is a stop for inspection, not automatic repair.
5. Once W clears, the local collector must first be observed low at an available receipt, then request collection. A held high cannot erase a newly visible receipt. Collection may stall. A cut while clearing A can leave a readable subset of the old receipt, so pickup may repeat. If all marks cleared, the receipt has already been surrendered. The collector is responsible for saving its copy before authorizing erasure. After clearance the owner's grant must also pass through neutral before the next admission.

## Unresolved

Use only a separate, initially empty slot with fixed format and trusted direct readback. The FF receipt of Until Heard conflicts with this code. A torn old-format receipt might imitate a valid new-format mark. There is no automatic migration or cross-version authentication.

Power loss resets both volatile domains. A cut may change any subset of the addressed bits towards the target, with no unrelated flips, delayed completions or damage to the other byte. An unrelated bit error can imitate a legitimate mark. Raw cause data and debug observations are private. A trustworthy persistent log, independent operator identification, guaranteed first-bit energy and the timing of the complete routed design remain outside these simulations.
