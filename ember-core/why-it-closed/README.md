# Why It Closed · PECAN

[**Try the bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/why-it-closed/Why-It-Closed.html) · [How recovery works](design.md) · [Reason circuit](receipt.sv) · [Tests](reports.md) · [Map](MAP.md)

Chris wondered whether PECAN could work backward from earlier receipts to recover a lost event. Give it 16 earlier receipts in **Same past**. Move through recovery with no new bit, then select **One new bit**. Identical histories separate when one set bit survives in a position assigned to the event.

**Torn receipt** shows the proposed fix. Reuse the same two retained byte locations as [Until Heard](../until-heard/README.md) with a different receipt format in a freshly provisioned slot. W still records the sender’s obligation to close the turn. A now uses matching marks in its lower and upper halves.

| A in hex | One surviving mark | Meaning |
| --- | --- | --- |
| 11 | 01 or 10 | The source withdrawal closed this attempt before a completed decision. |
| 22 | 02 or 20 | The local data strobe fired. |
| 44 | 04 or 40 | The decision deadline passed without a data word. |
| 88 | 08 or 80 | Recovery found an outstanding turn with no surviving event evidence. |

A complete pair authorizes clearing W. The private receipt remains available until a trusted collector takes it. No new grant fits in that slot in the meantime. The event tag cannot grant authority or identify a recipient. A policy hold and a silent deadline both count as no data. A local data strobe cannot establish delivery elsewhere.

## Simulation results

| Interrupted reason writes in the two reader simulations | Trials | Recovery |
| --- | ---: | --- |
| One of the two intended marks persisted | 2,304 | Exact in every trial |
| Both marks persisted | 1,152 | Exact in every trial |
| Neither mark persisted | 1,152 | Cause unknown in every trial |

These are exhaustive counts of the selected digital masks, fixtures and power choices. They are not measured failure probabilities. The two readers also kept the 119 existing fixture outcomes and suppressed all 6,864 tested withdrawal events. The separate history test ran 48 final turns, including different endings after matched prior receipts.

The isolated control and receipt logic mapped to 125 cells including nine volatile flip-flops, up from 67 and five in Until Heard. This excludes the reader, its new one-bit local observation tap, persistent memory, wiring and voltage monitors. Normal operation still has four byte writes. Explicit collection can delay reuse indefinitely.

## Replay

Open the downloaded HTML file offline. Extract the [whole repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) for the scripts. Run `python3 -B replay.py` from this folder to check the recorded outcomes. [Full Linux rebuild](reports.md)

## Unresolved

The first durable bit is still a physical requirement. If power can vanish before any trace lands, exact recovery needs independent evidence from the same turn. Pulse capture, reset timing, write ordering, collector durability and physical routing remain to be tested. Neither the previous nor current format may be substituted for the other on a live slot.
