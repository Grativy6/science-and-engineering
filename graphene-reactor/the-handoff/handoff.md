# The Handoff · Pick up between readings

[Cut the power](The-Handoff.html) · [Python model](handoff.py) · [Controller](handoff.sv) · [Receiver](receipt_inbox.sv) · [Tests](MAP.md#checks)

## Human notes

26 December 2026 · Chris Pang suggested two copies handing work back and forth in a save, read and write loop. He expected extra storage and a speed cost. Hearthline Engineering tested that idea at the point where the detector has measured only half of a pulse.

**The chip can resume from the last completed checkpoint.** It can repeat a partially finished calculation if it still has the original input. No amount of bookkeeping can recover a second observation that never reached any surviving device.

## Try the fork

1. Open [The Handoff](The-Handoff.html) at **Between ticks**. Bank B holds byte 24 (0x18). Cut both ends. The detector wakes up waiting for the second reading of attempt 1. Group 1 has cutoff 5432410.
2. With the protected source selected, resume. M and E have the **same** first code in this example. Switch the pulse and try it again. A difference of one count at the second tick reverses the answer.
3. Choose **Half-written**. A has a complete new result but B still owns the job. A cut here discards A’s proposed change. Move one step later and compare selector survivors 00 and FF.
4. Return to **Between ticks**, choose **Second tick lost** and reboot. Confirm the gap. The detector retires this attempt without inventing a label or advancing the receipt.
5. Try **Lost reply**. [Lights Out](../lights-out/lights-out.md) takes over. The receiver acknowledges a duplicate without a second acceptance.

## One processor, two complete snapshots

The implementation has a single arithmetic engine. Each data bank can hold the whole logical checkpoint. The writer touches only the inactive bank. The reader consults only the selected bank. There is no contest between two CPUs and no transfer of live registers from a dying power rail.

| Field | Meaning | Values |
| --- | --- | ---: |
| Last result L | Blank, E on turn 0, M on turn 0, E on turn 1, M on turn 1 | 5 |
| Attempt A | Toggles when a new first reading commits, even if the pulse is later abandoned | 2 |
| Work W | 0 ready, or 1–21 waiting for tick two with saved group W−1 | 22 |

Pack the byte as **22 × (2L + A) + W**. The 220 possible configurations occupy codes 0–219. An invalid selected code holds the controller. The factory image is bank A = 00, bank B = FF, selector = FF. The factory image is never reloaded on reset.

This is why the [21-state arithmetic design](../no-tables/arithmetic.md) matters. Both the 21- and 31-state alternatives need five live bits after tick one. Packing the same fields with the 31-state alternative would require 5 × 2 × 32 = 320 codes in this layout. Using 21 leaves room in one byte for the previous receipt and a distinct attempt marker.

The fixed source 9 is part of the wiring. A saved group preserves the information needed to choose M or E. It does not preserve the raw first code or an instruction pointer. To restart a control calculation, throw away partial offset arithmetic and recompute from the state and retained input.

### Logical state count

With the requirement to report the previous receipt, enforce the alternating attempt bit and distinguish ready from waiting, 220 logical states are necessary as well as sufficient. All five previous receipts are possible, including a fresh start. A cancelled attempt can toggle the input epoch without changing the previous receipt. For each of the ten combinations the device can be ready or waiting. The [21 representative first readings](../between-ticks/reachable.md#why-even-an-arbitrary-decoder-needs-21-states) are possible after any such history. Any two of them can be followed by a common second code demanding opposite answers. Thus each combination needs at least 21 distinct waiting states. Different previous receipts or attempt values are distinguishable by the required status interface. This argument assumes independent new pulses and a reliable, visible attempt status.

## Save, verify, switch, verify

The selector chooses B exactly when it reads 00. Any other value chooses A. The controller latches the destination and the complete new byte. It writes the destination, waits for durable completion and reads it back. It checks that the old bank remains selected. Only then does it program the selector. A final check confirms both the bank and the selected byte before admitting more work.

| Cut moment | Recovered work |
| --- | --- |
| Computation, staging write, staging readback | Previous checkpoint. A torn data byte is ignored even if it happens to look valid. |
| Selector write | Old checkpoint or fully verified successor, depending on the surviving selector. |
| After the switch, before the reply | Successor. Consult the durable stage before repeating an input. |
| While the receipt is traveling | On reboot reoffer the saved result. The receiver recognizes exact duplicates. |

**Invariant.** At entry the selected bank contains the current logical checkpoint. A staged write cannot alter it or the selector. During a selector write both banks already contain the two allowed endpoints. Every possible selector byte names one of those endpoints. Whichever endpoint survives is a valid starting image for the next update. This also covers repeated cuts. The spare bank may hold anything, so a retry always rewrites and verifies the inactive payload before switching. No generation counter is needed.

The argument assumes one serialized writer, three independently programmable locations, an addressed byte that may take any value if interrupted, stable unrelated bytes, a truthful readback barrier and reset that quiesces in-flight programming before new commands. The intermediate shadow is never trusted on its own. On a readback discrepancy the running controller enters hold. Failures that corrupt the selected bank, falsely confirm an unfinished write or roll back the selector after completion are outside the argument.

## Why two independently tearable byte locations alone cannot suffice

This lower bound concerns **standalone endpoint recovery**. At every interruption the surviving image alone must decode deterministically to the previous snapshot or its intended successor, without guessing a third state, consulting the sample source, recovering from an external log or requiring repair. An uninterrupted transition must finish. An update may use many serialized one-byte writes. Redundant encodings are allowed.

Suppose there are only two bytes. Lay out the 65,536 possible images as a square. Fix the other byte and change one byte. An interruption can yield **any** point on that row or column. So every write in a transition from U to V must use a line labeled exclusively with U or V. At least one such line must contain both labels, since an uninterrupted run changes its decoded answer.

Take the first-save transitions on three consecutive successful M pulses starting from blank. In the stated packing they are 0 → 24, 198 → 178 and 88 → 112. They are three pairs of disjoint logical states. A row for one and a column for another would intersect at an image that must belong to both disjoint pairs, impossible. Their three changing lines must therefore be parallel.

Every perpendicular line intersects all three and hence contains at least three distinct labels. No write of any allowed transition can use such a line. Only one coordinate can ever change. From the factory image the machine is then confined to one line, and the first write on that line already restricts it to at most two labels. It cannot run the three-pulse example. One byte alone has the same obstruction immediately. **Three locations are sufficient and minimal in this fault model.**

This lower bound changes if a program operation is guaranteed to leave the entire byte either old or new. A single packed byte would suffice under that stronger hardware contract. Persistent side information, simultaneous updates, an allowed repair state or a weaker recovery promise also change the question.

## What happens to the measurements?

The input handshake is independent of the receipt handshake. A first sample must name the next attempt bit. Once its checkpoint is selected, the source may release that sample. A second sample must belong to the same attempt. An explicit gap may instead close that attempt after old offers have been drained. The receipt turn advances only on a completed verdict. A delayed second sample from the preceding attempt is rejected. After two more attempts the tag can alias, so the link must exclude stale frames across reuse.

A reset with a waiting checkpoint re-enters the second stage. A ready checkpoint containing a receipt reoffers it before the source accepts a new first sample. Waiting certifies that the preceding result had already been acknowledged, because this was a prerequisite for accepting the new first sample. The receiver retains its own record. The paired fixture uses [the one-change memory rule](../lights-out/durable_tag.sv) and a stable source offer.

**Concrete impossibility.** Both of these legal histories give I = 1153926. Errors shown are added before nearest rounding on the two original binary grids.

| Pulse | Period | Delay | Errors | J |
| --- | ---: | ---: | --- | ---: |
| M | 0.1438844 | 0.078836241 | (+0.053, −0.053) | 5432410 |
| E | 0.143884437514055 | 0.08 | (−0.053, +0.053) | 5432409 |

After the first checkpoint both leave exactly the same saved work. If the second tick passes without capture during the outage, the histories are indistinguishable at restart. Even saving the whole first code would not settle the verdict. Sampling a later pulse answers a different question.

## What it costs

- **Persistent memory.** Three sender byte locations in both this design and the original implementation of Lights Out, with three more at the receiver. The previous three sender locations are repurposed. There is no requirement for a second detector. Storage for any protected input queue is extra.
- **Programming.** This fixed schedule uses two byte programs and two readback barriers per checkpoint. A complete pulse uses four sender programs in steady operation, compared with one for the mature receipt-only sender. The unchanged receiver encoding uses one more in steady operation, giving five versus two across the link. Cuts and retries can add writes. The selector is programmed twice per completed pair.
- **Time.** In the simulated no-stall adapter, after the input-accepting edge the first checkpoint took 4–23 controller clocks to become stable, the second 5–18 and a gap 4. Add the actual program stalls and time for the source to offer a stable second value. With a standard synchronous interface, a following handshake needs an eligible edge after readiness. These are not measured cycle times on hardware. The second sample must be captured on time even when the controller is not yet ready.
- **Logic.** The synthesized sender has temporary arithmetic, staging and control registers. It is larger than the original detector alone. The count excludes memory cells, capture hardware, receiver and power supervision. The proof concerns endpoint recovery, not minimum area or maximum throughput.

## Unresolved

Can the sensor provide a protected capture or enough hold-up time at the intended rate? What epoch width is necessary if samples can be delivered out of order? A general AI process would need to preserve its own model state, pending inputs and side effects. This experiment covers one sharply defined two-reading job.

[Play the lab](README.md) · [The hold-up challenge](README.md#the-hold-up-challenge)
