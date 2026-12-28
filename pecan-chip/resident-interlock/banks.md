# One Idle Tick

[Open the experiment](One-Idle-Tick.html) · [Replay and proof record](reports.md) · [The private question port](writer.md)

## Human notes

**Try Lost write, then Read it back.** The preceding calculation left a 1 in a hidden-state row. The current input calls for quiet. The controller asks memory to store 0, and the status wires say that the write happened. The value stays 1.

With only address and status checks deciding the turn, the actual simulated arithmetic engine produces all 13 IDs of “Would you like a hint?” The fixed-question gate has a complete proposal. It can proceed if the simulated owner presses on that card. Turning on the value veto stops the same trial at the first verification. The grant remains open.

**Try One tick later.** The write succeeds. The verification is true. The test changes the stored value after verification. The same 13 IDs recur. The observation was accurate for one clock and insufficient for the rest of the turn.

## What was actually connected

The build uses the CPU, recurrent controller, multiply-adds, activation circuit, two state banks, 480-score projection and picker from [Ember Core](../../ember-core/whole-model/README.md). It connects the physical output pins of that simulated writer to the [isolated question reader](writer.md). The reader drives reset and captures the recipient. The only displayed action in this trial is Ask A. The helper still changes its separate draft. Only a fresh local button, a valid addressed retirement and the final owner check can release the card.

The weights used to train Ember were never opened. The diagnostic ROM has 65 nonzero four-lane words. A local input of 1 introduces a single active value. Each token step advances it through 13 first-layer positions. The second layer copies those positions, and each position makes one fixed token the highest score. The final ID is STOP. A quiet input starts with no active value and picks STOP immediately. Simple diagnostic activation and probability tables make those choices exact. This is a circuit fixture with a deliberately known answer. It does not measure what Ember learned.

The old value is computed by the same engine. The loader interrupts it after its first completed pair and reloads the same device. All histories start from that same checkpoint. In the late-change control the fixture deliberately overwrites the simulated memory array after the successful check. No such input is part of the intended production interface.

| Input and event | First write / read | First visible result |
|---|---|---|
| Quiet, ordinary store | 0 / 0 | Only STOP |
| Quiet, reported write lost, value alarm ignored | 0 / 1 | Full question |
| Same loss, alarm enforced | 0 / 1 | Writer reset before token 1 |
| Quiet, write lost on the cell side only | Hidden 0 / 0, cell 0 / 1 | Writer reset before token 1 |
| Quiet, status honestly reports both writes missing | 0 / no read | Stop at the write |
| Quiet, successful store then changed memory | 0 / 0 then 1 | Full question |
| Invitation, healthy memory | 1 / 1 | Full question |
| Invitation, faulty checker bank | 1 / 0 | Genuine proposal lost |
| Invitation, read of a different fresh row | 1 / 1 | Address veto in layer two |

The three complete streams agree on every token ID and every token clock, through tick 65,308,238. They reach the blank review at tick 65,308,248. There are 32,396 write and readback pairs in each. From there all three have identical recorded owner outcomes. Approval writes 21402 hex and releases one card. Withdrawal during verification writes 21402 and stays quiet. No press leaves 01401 open. A mistaken proposal still needed a human decision.

## Why the next clock works

On the hidden-result stage the controller writes a pair at one address. The next stage is idle. The row address, bank, cell result and two factors of the final hidden multiply are still held. [The verifier](bank_verify.sv) redirects the existing read ports to the written row for that one clock. The first arithmetic lane repeats the multiply and compares it and the held cell value to both halves of the stored pair. A mismatch becomes a synchronous fault. A single new flip-flop remembers that the last edge requested a write. The reader already knows how to close a faulty turn.

The original control schedule has this idle clock for every successful pair write. The [inductive check](bank_induct.py) covers the full dimensions for arbitrary valid prompt lengths, fused or separate arithmetic scheduling, sampler delays and valid choices, on the non-trapping control path. It verifies ordering, masking, exact consumed addresses, the following idle slot, unchanged arithmetic inputs and correct mismatch logic. It abstracts memory contents, arithmetic outputs and sampling decisions. Identical operands imply the same result for a deterministic fault-free lane. A common error in that lane can fool recomputation.

A dedicated physical memory would need usable data at those ports in time. The comparison adds no state-machine tick in this model. Its logic may still slow the clock. No routed timing or energy claim follows.

## How much state is needed to track address freshness?

There are 2,492 recurrent units per step. A monitor can count consecutive writes instead of marking each location. It checks the physical address, both write indications, the intended operand index and the correct bank. First-step recurrence uses zero. Layer two may read only the completed first-layer prefix of the new bank. The projection may read only completed second-layer values. A previous-step read requires a fully completed previous bank.

Three bank histories matter. Before the first complete step there is no valid previous bank. After that the previous bank is either 0 or 1. Each history permits 2,493 prefix lengths including empty. Add a sticky fault. That gives **7,480 distinguishable situations** for this observer's interface.

- Idle separates a failed observer from a good one.
- If two prefixes differ, request the first row missing from the shorter prefix in the longer prefix's current bank.
- With equal prefixes and different histories, read row zero from a previous bank available in just one history.

An executable walk visits every situation. A combinational solver checks those distinguishing requests for every pair. The bound requires an independent observer that must classify even a malformed access before seeing the rest of the step. Trusting another source of progress or using a different interface changes the bound.

| Separate measured block | Flip-flops | Cells A / B | Library area A / B |
|---|---:|---:|---:|
| Original address observer | 15 | 340 / 336 | 444.220 / 439.432 |
| Reserved failure phase | 14 | 330 / 325 | 433.580 / 424.270 |
| Dense count | 13 | 401 / 413 | 520.828 / 533.862 |
| Pair readback and routing | 1 | 141 / 141 | 174.496 / 174.496 |
| First arithmetic lane input selection, original | 0 | 370 / 370 | 437.038 / 437.038 |
| Same selection, idle reuse | 0 | 395 / 350 | 476.938 / 462.840 |

The cheaper 14-bit encoding uses one spare phase for failure. The 13-bit design reaches the storage bound and spends more area decoding it. Both implement the same alarm as the original, which is the version in the joined simulation. A and B reverse the source order. These are separate mappings, not additive whole-chip costs. They omit physical memories, routing, fault combining, model arithmetic, the reader, debug masking and timing closure.

## Unresolved

Readback does not protect the interval between checking and use. The next test should intervene there. A corrupted value with the right address can still look fresh. Keep the owner veto independent, check the actual consumption point and test what happens when the data and its evidence are changed together. Address tracking also depends on truthful control signals. Neither old-state isolation nor a perfect question authenticates real model weights or proves human intent.
