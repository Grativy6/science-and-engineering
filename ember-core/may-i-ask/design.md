# A request can spend a grant. Only the panel can issue one.

[Replay](README.md) · [Frame and gate](ask_port.sv) · [Paired fixture](paired.sv) · [Controller](../../pecan-chip/the-last-word/dock_owner.sv) · [Seat rule](../../pecan-chip/save-my-seat/seat_reader.sv)

## Connection

The protected sequencer opens one frame per fresh inference. Only the token value, valid signal, halt and fault outputs cross from the simulated model. The matcher requires 1 through 12 in order, then STOP (0), then a clean halt. One changed symbol, an unfinished sequence or a trailing symbol spoils that frame. The only output is a pulse selecting the fixed card **Would you like a hint?** The model has no path to supply text to the display.

The experiment uses synthetic enrollment. It reserves the amber route for this single effect at seat index 1, slot 1, binding 1. The separate blue grant and other seats are unavailable to this caller. At a trusted turn start the adapter captures the selected reader, generation, binding qualification and last grant number. Only a readable, live, correctly bound snapshot qualifies. Reader replacement or loss of readability cancels the old turn. An offer made after the turn started cannot be adopted by the pending frame.

## Why a request cannot open permission

The amber digit d occupies the five low bits of the seat word. Valid digits range from 0 to 30. An odd digit is ready and an even digit is closed. Its grant number is ceil(d/2). The dock compares the captured ticket with the current seat, module, binding, route, number, reader and generation.

Hold the human inputs and stored state fixed. Even an arbitrary model can send at most one of two values on the request wire. Zero leaves the word alone. One can change the selected word only when the ticket matches an open grant. It changes d to d + 1, making it even. Neither operation can open a closed digit. Different requests can leave **different remaining balances** when a grant was available.

A ready first grant uses word 0x1421. Withdrawal and successful spending both leave 0x1422. This word alone cannot say whether a card appeared.

## Reading the signals

Each row of the `bus` array in [signals.json](../whole-model/signals.json) contains six fields in order. The first four are bit masks for request, write, display and idle. Bit zero is the withdrawn household, bit one the ready household. The final two fields are their seat words in the same order. The two docks see the same token bus. They are alternate trials, never redundant owners of one physical permission.

| Sample | Open grant with ASK |
| --- | --- |
| HALT | Both matchers present the same request |
| +1 | Only the open dock presents a write |
| +2 | Journal readback contains 0x1422 |
| +3 | The dock has verified retirement and armed the pulse |
| +4 | The display pulses once |
| +5 through +8 | The dock returns to idle |

An immediate write acknowledgment is used in this fixture. A stop clamps the output and a sampled stop cancels the turn. Permanent withdrawal needs a committed retirement. When the dock is busy, the panel must keep stop asserted and retire the grant after the transaction settles.

## Checks and limits

[Solver properties](properties.sv) compare the planner against an independent eligibility predicate with arbitrary binary reader images, owner headers, ticket number, readability, veto and either request. A frozen snapshot cannot qualify. A second check starts at reset with amber closed and unrolls 28 samples, allowing arbitrary model inputs, panel operations, read availability and write acknowledgments. It tracks the captured credit, journal changes and display. An independent reachability query checks that the display can actually fire.

[Directed circuits](cases.sv) also test a later grant, a retired grant, a repeated request, priority of withdrawal, changed binding, movement to another reader and failed readback. Of 22 sampled power cuts, two lose the card after retiring the grant. None allow two displays on a single grant. The tests use an ideal atomic word that survives reset.

This simulation assumes trusted turn framing, physical separation of controls and a single protected output path. It does not establish isolation of other displays, speakers, debug outputs or timing channels. It cannot interpret natural-language consent. An open panel grant can still be spent when a person meant to withdraw it. The time proof is bounded and uses clock-sampled controls.
