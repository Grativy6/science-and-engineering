# Replacing the reader without spending a grant twice

[Try the exercise](The-Last-Word.html) · [Policy model](dock.py) · [Signed transfers](transfer.py) · [Circuit](dock_owner.sv)

## The piece that stays in the house

Move the reader but keep one independent decision point on the physical route to both lamps. In the model it controls both directions of the transaction, including writes to the active reader’s ledger and the final start signal. A disconnected reader can have a complete copy and still be unable to start anything.

~~~text
                      independent human panel
                                 │
reader A ── checked port A ──┐   ▼
                             ├── interlock ──► amber / blue
reader B ── checked port B ──┘   │
                         one durable selector byte
~~~

This is a change to the [previous architecture](../save-my-seat/design.md). It must exist before the handoff or be introduced with the old path positively disconnected and all pending work settled. A reader that still has a bypass wire defeats the premise. The interlock can be small in mutable state. Its verification logic, private connections, provisioning and storage circuitry cost more than the selector byte.

The design uses a generation check at the final resource. A precedent is the sequencer described in §2.4 of [The Chubby lock service for loosely-coupled distributed systems](https://research.google.com/archive/chubby-osdi06.pdf#page=5). A request valid under an earlier owner must be checked where it could actually change something.

## Byte layout

For generation g, the value 2g connects A for even g and B for odd g. The value 2g + 1 freezes both sides. The controller can spend or change a binding only for the current generation and selected physical port. The first five values in hexadecimal are 00 (A live), 01 (frozen), 02 (B live), 03 (frozen), 04 (A live again).

There are 128 live generations, 127 intermediate stops and one fault value FF. After generation 127 the controller refuses another handoff. It never wraps. This is sufficient for the chosen example, not a universal minimum. Port IDs are pre-enrolled and every publication takes the other port. The generation binds the **whole reader**, independently of the seat binding and lamp grant counters inside each word.

## Planned handoff

1. **Quiesce.** The independent panel blocks new work, waits for accepted operations and pending output events to settle, and verifies that the output path is idle. A freeze arriving during a busy transaction cannot preempt it. The controller must acknowledge the freeze before a copy is trusted.
2. **Freeze.** Persist the odd selector and check it. Neither reader may spend, renew, remove or reassign. An interruption leaving the old selector means the old reader is still the owner. The independent maintenance clamp must stay engaged until a confirmed transition.
3. **Copy.** Read the four seat words directly from the now-stable source. Stage all four directory cards with their addresses, approved profiles, personal bookmark references and public enrollment. There is no dependence on the order of the four writes. Interrupted work can be retried while frozen.
4. **Verify.** The source signs a declaration naming the current generation, source and target, roster reference, directory and exact four words. The other reader acknowledges the exact source stamp ID and next generation with its own enrolled key. The application verifies the [Book of PEACHES Floor records](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/FLOOR.md) and recomputes the expected declarations. All four target words must equal the current frozen words, and all directory records must match. The verified inputs must remain fixed through commit. The circuit compares the 64 data bits and relies on a separate trusted checker for the directory, enrollment and signature predicates.
5. **Publish.** Commit the next even selector with an old-or-new write, verify it and only then release the clamp. No old reader or old-generation message is admitted. A ready grant follows its owner to B. Its next spend needs a fresh B ticket and a new module request. A spent grant stays spent.

The same signed packet sent to the other socket fails even if the recipient reader sees identical model weights. A request moved back to A after A → B → A still carries generation zero. The [test fixture](transfer.py) exercises an independent new enrollment of two reader issuers and twelve synthetic module keys. The earlier test keys were disposable. No authority is inferred from the previous public examples. The lamp test assumes the same protected fresh-input boundary as Save My Seat.

## Why there is at most one start

Consider one particular seat, binding, lamp and grant number. A live generation has at most one authorized port. Within it a start follows durable retirement of that exact grant. A reset before durability allows only the old state or the spent state, with no unconfirmed start. A reset after durability loses any volatile intent to start. Once the output has risen the spent state is already durable.

While frozen there are no starts or mutations at the source. Publishing a warm successor preserves exactly the previous ready or retired digit. A staged write alone does not allow the target to act. A cold successor begins unpaired with no grants. The selector cannot go backward and a previous-generation request is never current again. By induction, a second start for the same carried authority is impossible under these contracts. The guarantee is **at most once**. A cut after retirement and before the pulse can still cost a blink.

The [clocked model](dock_owner.sv) accepts only one command at a time. It latches the destination, word and intended output. The adapter reports a truthful durable completion. Readback gates any live pulse. Every reset must keep outputs off until the memory has settled. The safety case excludes rollback, corrupting unrelated words, false identity pins, an unchecked second output path, an untrusted directory acknowledgement and hidden queued commands downstream of the interlock. The designs are simulated logical circuits, not validated chips.

## A failed reader and a stale backup

Take the same backup of River’s ready grant in two histories. In one the reader breaks immediately. In the other River spends the grant and the reader then breaks before any backup update. The replacement sees identical evidence. Restoring the permission as ready in both histories duplicates a start in the second. Automatically refusing it sacrifices service in the first. A valid signature on a backup does not establish that it was the last committed state.

The cold procedure first fences the old port and verifies the separate directory recovery source. It writes four empty words to the target. A distinct trusted command may publish only that all-zero image. The family can re-pair and re-grant under the new generation. If the previous hardware cannot be isolated, leave the new route disabled. Lossless failover without access to the old reader would require an independently reachable, current record of each spend before the output, or an equivalent trustworthy witness. A periodic backup alone cannot supply that.

## Unresolved

This exercise gives the interlock the last word. If that component and every durable witness disappear together, no local reader can reconstruct which outstanding grants were already used. Replacement of the interlock, coordination across multiple isolated outputs and real memory barriers need their own tests.
