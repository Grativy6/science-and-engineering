# Lights Out · What survives when the power stops?

[Try the blackout](Lights-Out.html) · [Original nametag](../no-tables/nametag.md) · [Python model](lights_out.py) · [SystemVerilog](durable_tag.sv) · [Checks](MAP.md#checks)

## Human notes

26 December 2026 · Chris Pang asked Hearthline Engineering whether the nametag could keep continuity across power loss. He pointed out that the chip itself already has continuity.

**The fixed name survives. The moving part is the word “last.”** Here source 9 is physically represented by four constant output connections in the design. Power loss stops it driving the pins. It has no operation that erases the identity. When qualified power returns it drives 9 again. The [old turn register](../no-tables/tagged_ticks.sv), by contrast, initializes to zero on session reset.

A self-contained computer could expose a description of its architecture, capabilities and fixed model on boot. That gives it something stable to read about itself. Two copies with the same description can still have different histories. The smallest example in this room is two identical detectors, one of which has accepted a result the other has yet to see.

## Try the cut before the reply

1. Open [Lights Out](Lights-Out.html). Both stamps say **9 · 1 · M**. The receiver has accepted that result. The acknowledgment is still in flight.
2. Choose **Cut & reboot** with **Both** selected. The stamps remain. Temporary work resets.
3. Choose **Restore & settle**. The sender repeats the saved result. The receiver replies without a second acceptance. Its count remains one.
4. Choose **Submit M** and settle. Even though the verdict repeats, the new stamp is **9 · 0 · M**.
5. Select **Interrupt a write**. Try 00 and FF in separate runs. The old turn or the new turn can survive. The name stays fixed.

The count displayed below the experiment belongs to an independent observer. It is not available to either side. Undo and Fresh pair are simulation controls.

## Which memory do we need?

| Required knowledge at one endpoint | Logical states | Retained binary bits |
| --- | ---: | ---: |
| Its fixed source number, already in the wiring | Fixed | 0 changing bits |
| The most recent turn after initialization | 2 | 1 |
| Most recent turn **and** verdict | 4 | 2 |
| Those four receipts plus “no receipt yet” | 5 | 3 |

This counts the information needed if one endpoint must recover its own answer locally. It does not count an external clock, storage controller, identity pins, volatile transaction state or physical redundancy. The simulated link gives both endpoints an independent copy. The toy hardware model uses **three logical bits per endpoint** with a deliberately conservative mapping to **three independently programmed bytes per endpoint**. The implementation therefore assumes six physical byte locations across the pair. No claim of a minimum byte layout is made.

## A one-change code

Call the validity bit V, the verdict bit X and the remaining bit Y. X is 1 for M and 0 for E. Read the turn as X XOR Y. The source name is separate.

| Saved V X Y | Receipt |
| --- | --- |
| 0 · · | Blank, whatever has been staged |
| 1 0 0 | 9 · 0 · E |
| 1 0 1 | 9 · 1 · E |
| 1 1 0 | 9 · 1 · M |
| 1 1 1 | 9 · 0 · M |

A new result always reverses the turn. When the verdict repeats, flip Y. When the verdict changes, flip X. In the second case both the decoded verdict and the decoded turn change together. Y stays put. This is a two-bit Gray encoding of the allowed transitions.

Each live update therefore needs **one logical cell change**. Every allowed transition changes the required answer, so zero changes cannot suffice if the endpoint has to recover that answer by itself. A direct copy of turn and verdict into two separately written bits can tear when both change. For instance, updating (1,E) to (0,M) as 10 to 01 can leave either 00 or 11, both plausible but wrong.

During the first publication, leave V clear while preparing X and Y. Read back each selected address before advancing. Set V last. A cut before publication can leave either data bit prepared, but the record still reads blank. If the next attempted verdict differs, the writer recomputes the target from scratch. It never reinterprets the staged data as an old turn.

The toy adapter decodes byte 00 as one and every other byte as zero. It requests 00 or FF, writes only a differing cell, and assumes only that one address can change on a cut. All 256 survivors therefore decode to one endpoint or the other. Packing X and Y into a single byte would require a different fault guarantee. It would allow arbitrary damage to both logical bits under the current model.

## Commit, retry, acknowledge

The link carries one outstanding result on one paired channel. The receiver knows the expected source. The source keeps its last durable frame until it knows that frame was accepted. The receiver keeps its own last accepted frame. Both may lose power independently or together.

- **Commit** occurs when the sender's persistent image first decodes to the new result. The physical write may reach that endpoint even if a cut hides the completion signal. Before this point an attempted measurement can disappear.
- **Acceptance** occurs when the receiver's persistent image first decodes to the new result. A live receiver acknowledges only after readback. A recovered receiver can acknowledge an exact duplicate without writing again.
- **Release** occurs after a matching acknowledgment for the active offer. Only then can a new verdict begin. If the sender reboots with a record it offers that same record first, even if an earlier acknowledgment had already reached it.
- **Retry** leaves the turn unchanged. A source mismatch, wrong first turn or conflicting verdict with the current turn cannot replace the receiver’s record.

### Why this works

Starting blank, either both records agree or the sender is one result ahead. If they agree and the sender is free, a commit creates a single next turn. While ahead, the source cannot take a new result. A lost frame leaves the sender ahead. Acceptance restores agreement. A lost reply leaves the two records equal. The repeated offer in this case is identical to what the receiver already holds. No second acceptance occurs. Because each persistent update can only leave the earlier or later endpoint, a reset at any of these steps preserves the invariant. With stable power, a progressing memory adapter and eventual successful transfers and replies, an outstanding committed result reaches acceptance and both ends can become ready again.

This proves a promise about the two durable records. It does not preserve a measurement interrupted before the sender committed it. It also does not tell the sender, immediately after reboot, whether the other side already saw the frame. That uncertainty is why it repeats the same frame.

## Where it breaks

- A delayed copy of **9 · 1 · M** can look fresh after the receiver has accepted a later **9 · 0 · E**. This scheme assumes no old copies or acknowledgments survive into a later exchange. It tolerates omission and retry of the current exchange. It does not handle arbitrary reordering.
- Two devices built with the same source number are indistinguishable at this interface. The number is not authentication or permission.
- Rolling back either record, erasing one endpoint, or allowing one failure to change multiple addresses breaks the premise. Reset and erasure are different operations.
- A physical lamp can still have flashed before a later storage operation. If the only observation is a separate ledger, a cut just before the flash and one just after it can leave the same record. An acceptance in this design is the persistent change itself. A downstream person, actuator, OS or model doing work requires its own completion rule.
- These receipts cycle. The latest entry is a checkpoint, not an event archive or a unique lifetime counter. A rebooted model could read this checkpoint without recovering an unfinished thought.

## Interface and limits

The [RTL controller](durable_tag.sv) receives a synthetic one-bit verdict. The [original detector](../no-tables/five_bit.sv) produces such verdicts. They have separate flow-control contracts. A real connection must prevent a new pulse pair from completing while the link is busy or provide buffering. The original five detector bits do not include this link. Its reference wrapper synthesized to 12 volatile control flip-flops in addition to the external nonvolatile storage. The test supplies the power and memory adapters. No household wiring or physical outage was involved.

## Unresolved

Which independent storage cells, endurance and power-fail behavior are available in the intended device? Should a real measurement ever be allowed to disappear before commit? What does the household want the machine to remember when the equipment itself is replaced?

[Return to the experiment](README.md) · [Next challenge](README.md#the-interrupted-measurement-challenge)
