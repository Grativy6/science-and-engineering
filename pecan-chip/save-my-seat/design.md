# A stable address and a fresh request

[Play](Save-My-Seat.html) · [Reference model](reader.py) · [Signed exchanges](backplane.py) · [Reader and sampler](seat_reader.sv)

## What moves and what stays

Imagine four sockets on one motherboard. The local network carries envelopes to a stable address. Its cache can be wrong. The independently protected reader is the one place that decides whether a packet may operate the lamp. The network never needs a copy of the grant ledger to route a message.

~~~text
 Sam       River       Lee       Jo
  │          │          │         │
  └──────────┴── message bus ─────┘
                     ⇅
             checked envelopes
                     ⇅
owner panel ─► household reader ───► amber / blue
                 │        │
            seat words    └── owner-controlled directory
~~~

River may change which device supplies the service behind H1/seat-2. The directory stores a reference to Juniper’s approved model and a synthetic page number. The [persistent test](desk.py) checks River’s independent panel approval before returning that page to a currently paired Juniper module. It denies a different family member and Iris. The test models panel approval with a trusted harness input. It does not authenticate people by name. Replacing a module does not remove information it already learned.

## One grant, one installation, one lamp

The [earlier owner](../under-one-roof/README.md) accepted a held request after a new grant. This design changes the request contract. The reader first **commits** a new grant. It can then issue a signed challenge naming the exact household address, installed module key, model reference, binding epoch, lamp, action, count and grant number. The reply names the challenge’s stamp ID and repeats the same context.

[Book of PEACHES Floor v1](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/FLOOR.md) checks the declaration bytes and presented signature. The separate [application rule](rubric.md) checks expected issuers and matching scope. The example timestamps are deliberately identical. After checking the message, the protected side supplies a 13-bit tag for the reader’s final comparison. The five fields use 2 address bits, 2 module bits, 4 binding bits, 1 lamp bit and 4 grant bits. Only this trusted path can assert that a packet was verified. The compact tag cannot substitute for the signed evidence. The relay supplies a destination and requested lamp, which the reader checks against the tag.

The example uses a fresh synthetic household enrollment. J1 and J2 have the same toy Juniper model and different keys. The original Cinder classroom artifacts are used as reference material only. No earlier signer authorized this installation.

## Two different ways a request can be old

**In transit.** River’s J1 has B1, amber G1. While its request waits, the panel renews. The word changes from 0x1401 to 0x1403, opening G2. The G1 signature can still verify. The final comparison rejects it without changing 0x1403. A new G2 request retires that grant as 0x1404. A second G2 delivery fails too.

**At the source.** A module that simply signed every high input on receiving a new ticket could turn an old held request into a new one. The protected sampler resets its low-seen flag for a new ticket. It requires low, then high under the current ticket. Another copy of the same challenge does not reset a used latch. Reset requires a new low. This stricter rule can miss a legitimate press when no low was sampled. We accept that availability cost in this model.

The signed fixtures issue challenges after the matching durable state exists. The verifier checks a signed reply against the exact supplied challenge. The chip then matches the still-current grant tuple. This permits old copies within the *same* still-open grant to compete for one spend. Renewal, removal or reassignment retires the old context. There is no calendar expiration here. For the role of verifier-provided freshness information, see [RFC 9334 §10.2](https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2).

## The seat word

| Bits | Meaning |
| --- | --- |
| 15–12 | Non-repeating binding number B1 through B15. Zero is the empty factory state. |
| 11–10 | Empty, original, spare or alternate AI |
| 9–5 | Blue grant state |
| 4–0 | Amber grant state |

For either lamp, zero means no grant yet. For g from 1 through 15, code 2g − 1 is ready and 2g is retired. Code 31 is invalid. Renewal advances to the next odd number whether the last ticket was spent or unanswered. Trying to renew G15 closes it and issues nothing. Retirement changes only the chosen ready digit to its following even value.

A pairing consumes a new epoch and zeroes both lamps. Unplugging clears the module and grants while retaining the epoch. Pairing again consumes the next epoch, even for the old key. At B15 a further pairing leaves an empty, exhausted seat. The other seats’ words do not move. The independent enrollment table and owner directory must survive as well. The four 16-bit words are only mutable control state.

## Why an old packet cannot come back

Fix a trusted enrollment and seat. Consider an old message bound to (B,G) for a particular key and lamp. The only successful spend matches the current binding, expected module, lamp and open grant exactly.

- Within one binding the grant number never decreases. Spending G closes it. The next grant is strictly greater.
- Removing the module disables both lamps. Installing one always moves to a larger B. Reusing G1 on a spare is safe because B changed.
- A message moved to another family member or lamp fails the address or lamp comparison. A valid envelope cannot combine fields from two different signed decisions.
- A single owner serializes mutations and checks the live word at acceptance. No simultaneous reader can independently consume the same still-open grant.

These facts remain true at each successfully committed endpoint. The actual clocked owner latches the command address and target word, waits for durable completion, checks readback, then issues a single volatile start. Recovery never reconstructs the start. A failure before commitment can leave the old grant valid. If the commit survived but the start did not, the grant is spent and the lamp can stay dark.

**A panel click is not durable completion.** If power interrupts a renewal or unplug and the old word survives, the previous authority may still exist. The independent physical inhibit must cover an uncertain change through restart. Check the committed state and finish retirement or reassignment before releasing the clamp. The cut fixture holds that interlock on uncommitted administrative changes. The software and hardware both assume an honest, non-rollback storage owner. A memory or reader restored from a previous image breaks the premise.

## The eight-byte comparison

The circuit has four independent 16-bit atomic words. It accepts one serial operation at a time. It leaves bus scheduling to the transport and makes no turn-order promise. A maintained pause suppresses starts and allows removal or retirement. Atomicity is a requirement on the actual memory system. [TI’s FRAM utilities](https://www.ti.com/tool/MSP-FRAM-UTILITIES) are an example of a documented 16-bit memory contract worth checking for a chosen part.

One reachable factory word, plus 15 epochs with either an empty seat or three installed choices each holding 31 × 31 lamp states, give **1 + 15 × (1 + 3 × 31²) = 43,261** distinct seat records. The [packing check](packing.py) reaches every record by panel operations and verifies an invertible numbering. A complete, directly readable seat record needs 16 bits. This is a storage count for this interface.

The optional software design packs four ranks as digits in base 43,261 and uses the low two bits for rotating priority. There are 4 × 43,261⁴ = 14,010,260,420,409,610,564 combinations, fewer than 2⁶⁴. It preserves the earlier turn rule under the new request checks. Its eight-byte state must commit as a whole to make the spend and priority update indivisible. The circuit does not assume a 64-bit atomic write. The model does not justify composing four independent writes as one transaction.

## Where the guarantee stops

The motherboard may drop, delay, reorder, duplicate or misroute envelopes. It cannot alter the owner’s enrollment, act as the human panel, rewrite a verified tag, expose an unauthenticated control port or bypass the lamp path. A compromised module could generate another low-to-high event after renewal. Even a genuine new decision might have been prompted by repeated old text. The reader cannot infer the age of an idea from a message alone.

The next hardware question is how to keep the request source isolated and bind its sampler to the actual model output. The [RATS security considerations](https://www.rfc-editor.org/rfc/rfc9334.html#section-11) describe why isolation matters. The simulator does not establish privacy of network traffic, key custody, physical storage reliability, behavior on a malicious host or continuity beyond the enrolled checkpoint and approved bookmark.

## Unresolved

If the reader itself has to be replaced, how can a person carry forward the seat and its bookmark without leaving two live readers able to spend the same grant? The earlier [copied journal experiment](../one-blink-between-two/README.md) is the negative control.
