# Can PECAN be a nametag and a short list?

[Try the gate](The-Short-List.html) · [Circuit](next_receipt.sv) · [Measurements](results.json)

For one fixed route the part that remembers **who may speak next** fits in two state bits. The rest of the system supplies the meaning of a live port, a fresh grant, and a permitted answer. This is a useful place to draw a physical boundary.

## A concrete handoff

For this test I chose three short tags. Ember 01 proposes a tray question. Cinder 02 passes the same fixed question to PECAN 05. Only the ordered pair can ask. Neither model can approve its own request. The chip names denote synthetic sources. No real model or device was connected.

Both receipts must name destination 5 and action 2. On each receipt the declared sender and its trusted local source number must match the current step. The source number comes from the local handoff circuitry. The motherboard cannot set it in this model. The exercise uses two distinct local events in one uninterrupted grant window. It does not bind arbitrary messages, model weights or documents to each other.

| State | What is still allowed |
| --- | --- |
| 00 · Locked | Wait for a quiet tick with the window closed and the reader ready. |
| 01 · Ready | An empty opening tick starts a grant. |
| 10 · Expect Ember | A live 01 receipt for this reader and action advances to 11. |
| 11 · Expect Cinder | A live 02 receipt produces one request and returns to 00. |

Silence holds the active step. A wrong receipt, loss of policy, stop, loss of readiness or sampled reset locks the route. A quiet closed tick clears any unfinished pair. A grant held high over reset cannot restart it. The trusted owner or panel supplies the window. There is no automatic timeout.

The tray question is fixed. The next reader edge still needs independent confirmation of the same job in the prompt-response example. The reader can otherwise wait for confirmation while permission remains live. It keeps checking policy through release. With immediate confirmation, counting the opening tick as 1, Ember arrives at 2 and Cinder at 3. The reader can answer at 11. A visible **Hold** says the histories disagree. Cancellation suppresses the entire strobe.

## Why two bits suffice and why one cannot

Consider the output of the small guard before the owner and history gates. Hold readiness and policy true, reset released and stop low. Use a valid live receipt on each named step. All four states can be reached.

- A lone Cinder receipt distinguishes 11 from all other states.
- Ember then Cinder distinguishes 10 from the remaining 00 and 01.
- One quiet open tick, then Ember then Cinder distinguishes 01 from 00.

Those continuations require four different states in any deterministic implementation with the same pins and responses. Two bits suffice and one cannot. This minimum is local to this exact protocol. It includes remembering that a quiet, closed grant was observed after a reset. A trusted external pulse generator could carry some of that work instead.

## What the gate can see

The comparison circuit reads the claimed name as its source. Its request wire is observed only in the test. The actual reader is connected to the port-checking guard.

| Same fixed question | Names alone would request | Live-port guard requests | Actual output |
| --- | --- | --- | --- |
| Correct live pair and confirmation | Yes | Yes | 3 trays |
| Copied pair on the bus | Yes | No | Silent |
| Genuine first step and copied second | Yes | No | Silent |
| Pair in the wrong order | No | No | Silent |
| No owner confirmation | Yes | Yes | Silent during the test |
| Last-edge veto | Yes | Yes | Silent |
| Other saved history | Yes | Yes | Hold |
| Old pair incorrectly marked live upstream | Yes | Yes | 3 trays |

The last row deliberately repeats the first row’s electrical inputs under a different history. Identical inputs and initial state force identical behavior. Printing a longer name would leave that problem unchanged. A concrete design would need to establish which local model controls each port and whether an event was produced for this grant. A buffered link needs a way to discard or distinguish old events before reopening. [Who Asked?](../../pecan-chip/who-asked/README.md), [Save My Seat](../../pecan-chip/save-my-seat/README.md) and [Just the Messenger](../just-the-messenger/README.md) explore parts of that boundary.

The stand-alone guard used two flip-flop bits and 33 abstract Yosys operations, including its state element. The measurement excludes the other model chips, physical source selection, consent panel, power-on behavior, retained memory and history reader. The reader’s internal history word still selects which questions can be answered. If a design only needs to route that one proposal, the two-bit guard is an interesting small component. It cannot replace the complete household reader.

## Unresolved

Can a replaceable model module deliver a fresh event without leaving a stale one queued through a reset? A useful next test would put an explicit one-entry buffer at that boundary and let the source and reader restart independently.
