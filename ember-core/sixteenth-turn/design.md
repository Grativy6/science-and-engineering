# Turning around at the end of the row

[Guide](README.md) · [Controller](rolling_turn.sv) · [Arithmetic and bounded properties](proof.sv) · [Evidence](MAP.md)

## The old message

In the [comparison](seam_tb.sv), G1 through G15 end quietly. We retain the protected label from G1 and replay an identical question first under that label, then under the newly issued G1. The question symbols come from the [synthetic ASK example](../this-turn-only/signals.json). Arrival order, initial authority and question content are held fixed.

The control discards the old generation and substitutes the current one. This reproduces what the gate could observe if only the short ticket arrived. The old request displays the card. The intended request gets nothing. Keeping the original generation reverses the outcome. Both paths show exactly one question.

Two histories give a limit on reuse. Suppose an old request can still arrive, its complete observable label has been issued again and its contents match the current request. At the same reader state, the next input could be either the legitimate fresh delivery or the delayed old one. Their observable inputs are equal. A deterministic decision is therefore equal. Randomness gives the same distribution in both cases. Accepting fresh requests while always refusing the indistinguishable older copies is impossible. A design needs either some distinguishing information or a reason old copies can no longer arrive.

## What is protected

Each seat’s existing 16-bit word holds binding, module, blue and amber fields. The amber low bit stays zero in storage. The other four amber bits hold a physical position p from 0 to 15. The bench adds a separate 16-bit generation g for this seat and route. The gate makes the actual eligibility decision through the previous [turn controller](../this-turn-only/turn_guard.sv), [question port](../may-i-ask/ask_port.sv) and PECAN [dock](../../pecan-chip/the-last-word/dock_owner.sv).

Every funded source label carries the generation alongside the original 8-bit reader fence and 13-bit seat ticket. Generation is checked on each symbol and on HALT before the original ticket check. A stale label cannot consume credit. Unapproved turns have no usable grant. A trusted fault or end input can still cancel the turn.

A protected source must attach the label before any delay. A forwarding service must preserve the original label. Restamping an old request on receipt would recreate the failing control. This simulation assumes that the label is authentic and bound to its message. It does not provide a physical authentication or untrusted-network protocol. A deployed upgrade would have to reject old-format incoming messages, protect both words from rollback and use the new decoding rule wherever the stored position is read.

## A reversible encoding

Let k be the number closed in this generation, from 0 through 15. If g is even, k = p. If g is odd, k = 15 − p. Complementing four bits subtracts the value from 15. The same four XOR gates can therefore encode and decode a slot in separate operations. All bits outside the position remain unchanged.

The total number of reservations recorded is **N = 15g + k**. It counts approvals that reached durable closure, including silent and interrupted ones.

| Boundary | Generation | Position p | Closed k | N | Seat word |
| --- | ---: | ---: | ---: | ---: | --- |
| Last slot closed | 0 | 15 | 15 | 15 | 0x143E |
| Generation advanced | 1 | 15 | 0 | 15 | 0x143E |
| New G1 sealed | 1 | 14 | 1 | 16 | 0x143C |
| Next last slot closed | 1 | 0 | 15 | 30 | 0x1420 |
| Generation advanced | 2 | 0 | 0 | 30 | 0x1420 |
| New G1 sealed | 2 | 1 | 1 | 31 | 0x1422 |

At k = 15 a fresh approval can advance g if g is below 65,535. The physical position stays fixed. Reversing the direction makes the same position represent zero. The total remains 15(g + 1). After generation readback succeeds, the original gate seals G1 with an ordinary seat write. Every seat seal increases N by exactly one. There is never a live label at k = 0.

A cut before the high write leaves the old row full. A cut after that write leaves the next row at zero. A cut after the seat write consumes the number, even if no live ticket emerged. At every boundary a reboot clears the temporary gate and waits for a neutral panel and a fresh decision. It never infers permission from either word. Repeated cuts can cost numbers, but they cannot decrease N within this model.

Since each released funded label requires its own increment, the pair (g, Gk) is never issued twice. No newly issued label can match an older one. The last pair is (65535, G15). At that endpoint no further funded turn is allowed. The label space provides 65,536 × 15 = **983,040** reservations, a finite bound. If only one extra bit were available to distinguish generations, the same rule would give 30 under the corresponding atomic storage assumption.

## What the argument assumes

The actor and route stay enrolled. There is a single serialized writer. A power cut leaves either the old or the new value of one word, with truthful write acknowledgment, no delayed completion after reset and no rollback. The generation and seat move together if a trusted reader is replaced. The gate has trusted command, end and reset lines. The simulator uses synchronous observations and one fixed display. This reasoning is conditional on those assumptions. It supplies no physical timing, endurance or tamper test.

## Unresolved

Could a trusted transport establish that all older packets, buffers and backups have been invalidated before label reuse? Without that evidence or a new protected identity, the safe endpoint remains a refusal to wrap the generation itself.
