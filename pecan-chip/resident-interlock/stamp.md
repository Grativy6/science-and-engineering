# This Sample

[Try the comparison](This-Sample.html) · [One-bit damage](wires.md) · [Replay and evidence](reports.md)

## Compare Fresh and After reset

In both second attempts PECAN receives 00001 at the press on the five-wire reader. The date matches, parity passes, the grant is open, and the requested action is Blink for A.

- **Fresh** has a panel showing Blink for A. The reading is current.
- **After reset** has a panel showing Guide A. The reading came from the earlier run before the person pressed anything. That run was interrupted and the same resident loaded again. The packet survived elsewhere for 18 clock ticks.

The test directly compares the entire sequence of receiver inputs and decisions in the new attempt. The reader cannot tell them apart. Both spend the grant and start the lamp. A second controller observing the panel directly refuses the changed card. No new grant or old press was needed. The sensor reading was the thing that traveled.

A protocol that accepts both the healthy history and an externally supplied replay indistinguishable from it cannot make opposite decisions at that port. A counter of any finite width will eventually repeat if reused. Here even two different widths both repeat after the same reset. Keep the deciding observation on a short protected path with an enforced age limit.

## What a few bits buy

Both endpoints share a trusted sample clock and reset. The sensor reports three card bits, a one- or two-bit sample counter and one odd parity bit over the entire word. The receiver rejects a different date or a parity mismatch. Two versions were built.

| Design | Maximum old age rejected | Counter storage across both ends | Total flip-flops | Total cells A / B | Library area A / B |
|---|---:|---:|---:|---:|---:|
| 5 return wires | 1 clock | 2 | 48 | 585 / 539 | 869.554 / 811.300 |
| 6 return wires | 3 clocks | 4 | 50 | 569 / 594 | 854.392 / 878.598 |

The limit includes clocks during loading. The receiver does not use the channel for a bound resident until the loader has already consumed enough samples to exclude any pre-reset word inside the bound. If a stopped clock or saved packet violates that assumption, the guarantee does not apply. The proof allows a different delay and a different flipped wire on every sampled edge.

At these widths every healthy symbol gets its own report within a phase. All intact words have odd parity. A changed bit moves the packet to even parity. An unchanged delayed word has a different phase within the bound. A protected date rejects **both faults together**. The folded four-wire and unprotected five-wire controls each detect either fault alone, yet both accept an old match with bit 3 flipped. Try **Delay + flip**.

For this fixed, memoryless sensor code, require the receiver to recognize the eight [card classes](wires.md) immediately, flag every old word up to age D even if the card agrees, and reject any one error, including on a stale word. Within D + 1 consecutive active phases, the 8(D + 1) symbols must have distinct words with distance at least two. In one phase this follows from the required card distinctions. Between phases, equality or adjacency would let a stale report arrive as a valid new one with at most one change. Pairing the possible words along bit zero gives an upper bound of half the word space. For D = 1 and D = 3 the odd words exactly fill this bound. This is a return-wire bound for a strict integrity flag without side information. It does not minimize transistor count or cover longer protocols.

## Keep data off the emergency clear

Changing the date on an otherwise healthy link made the asynchronous control lose a valid blink. The transmitted phase and the receiver clock do not arrive simultaneously in the delayed simulation. The press still counts and the write succeeds. The brief disagreement clears the live ticket. Attaching the integrity check to the raw emergency stop makes availability depend on how the packet settles.

The repaired circuit uses the sample at offer, review, write and final decision. An invalid write-edge sample clears the existing owner ticket synchronously. A final bad sample bars the output directly on the decision edge. The owner's physical stop still clears the live ticket asynchronously. The [source specialization](stamp_root.py) makes these changes in a fresh build without altering the recorded parent designs. In both mapped orders, the packet reaches two asynchronous clear inputs in the control and zero in the repair. The owner stop reaches two in both. Other physical inputs and logic still need timing review.

The two input orders reverse the area ranking. The paired estimates include the synthetic resident and controller. They exclude sensors, clock distribution, the physical link, journal storage and the real model.

## Unresolved

The stop-pulse cases reveal a different gap. After approval the owner ticket remembers a brief withdrawal. Before approval it has nothing to clear. A stop between samples in review can disappear before the next press. Should it end the entire offer? Try a sticky veto from the moment the card is offered. Physical minimum pulse width, safe reset release and control of the last observation remain open.
