# The little nametag · One bit of continuity

[Try repeated results](No-Tables.html) · [Five-bit detector](five_bit.sv) · [Tagged output](tagged_ticks.sv) · [Checks](MAP.md#checks)

## Human notes

On 26 December 2026 Christopher D. Pang proposed a fixed source identity and a minimal marker for consecutive results. **Within one ordered session, the next completed result from a source must have a different turn mark from the preceding result, even if its readings and verdict repeat.**

### A receipt you can follow

The viewer uses a four-bit constant for source 9. A completed frame is read at the edge where the second sample is accepted. Its payload is source, turn, verdict. The verdict bit is 1 for middle-heavy and 0 for ends-heavy.

| Event | Source | Turn | Verdict | What the receiver sees |
| --- | --- | --- | --- | --- |
| First M result | 1001 | 1 | 1 | 9 · 1 · M |
| Same result again | 1001 | 0 | 1 | 9 · 0 · M |
| Same result once more | 1001 | 1 | 1 | 9 · 1 · M |

No receipt is issued for a first reading alone, a stall or an aborted pair. In the viewer the last received frames remain on screen for inspection. Their storage belongs to the simulated receiver. The logic has no queue and waits for no acknowledgment.

### The minimum depends on what the reader already knows

- On a wire dedicated to one source, the wire itself identifies the source. An existing binary verdict needs **one extra turn bit**. Without it two consecutive equal verdicts have identical payloads. One toggling bit is sufficient for the stated promise.
- If the frame must contain the verdict as well, the minimum is **two payload bits**. Both verdicts are possible on either turn. A valid strobe or framing convention tells the receiver when to sample. Clock, reset and handshake wires are outside this payload count.
- For N possible sources on a shared link, each capable of either verdict on either turn, a fixed-width payload needs at least 4N words, or **ceil(log₂ N) + 2 bits**. A 16-source assignment therefore needs six bits total. A 32-bit source field produces a 34-bit payload.
- If the requirement instead is to report exactly which of the 21 original ranges fired, that is additional information. The simple turn receipt does not reconstruct the first code, its range or the full measurement.

### Can the five saved bits also hold the turn?

With the stated alternating convention and no feedback from a counter, no. The [21 representative first readings](../between-ticks/reachable.md#why-even-an-arbitrary-decoder-needs-21-states) are each possible after either parity of completed pairs. Fix one parity and every two representatives need different states because they have a common possible second code requiring opposite decisions. Change parity and any two still need different states. For distinct representatives reuse that same second code. For two copies of the same representative choose any valid continuation. The turn marks differ. Thus the device needs at least 42 distinguishable in-progress states. Five bits offer only 32.

Six flip-flops suffice. The implementation uses five for the detector, including idle, and one for the previous turn. The 31-state detector plus idle fills exactly 32 words. Its product with two turns fills 64. A separate always-available observer can own the extra bit if the detector itself must stay at five. That moves the memory across the boundary. It does not remove the information requirement.

### How far the tag follows

In an ordered stream a single omitted result causes the next observed turn to repeat. A duplicate can look the same. Two omissions can be invisible. The first and third frames above match exactly. This tag cannot unambiguously identify a run across an unbounded history. A bounded run counter or a separate durable log would be a different design.

The detector reset cancels an unfinished pair and leaves the turn alone if the observer is still powered and its session continues. Session reset restarts both. When the observer loses its state, the first frame can repeat a previous session’s tag. No durable continuity, proof of delivery, authentication, or permission to act is implied. A source label identifies what the circuit was configured to claim.

### Baking in an ID

The parameter SOURCE has no runtime write port. Its bits become fixed output connections. In the generic synthesis run, widths of 1, 4, 8, 16 and 32 bits each gave the same 1,485 generic cells, including six flip-flops. The untagged design gave 1,477 cells including five flip-flops. This comparison excludes package pins, routing, test, power and manufacturing.

Two instances given the same constant produced the same labels on identical traffic. The design can distinguish channels assigned different constants. Making otherwise identical copies does not give each one a unique serial number. A product needing that would need an assignment mechanism, such as an external address or separately provisioned nonvolatile bits. The cheapest option depends on where the tag travels and who needs to recognize it.

## Unresolved

How large a gap must be detectable? Who remembers the session across a power failure? Those answers determine whether a turn marker suffices or a durable sequence is needed.

[Return to the experiment](README.md) · [The power-cut challenge](README.md#the-power-cut-challenge)
