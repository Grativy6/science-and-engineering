# The Lamp Writes Back

[Try the reader](The-Lamp-Writes-Back.html) · [At the Lamp](atlamp.md) · [Circuit checks](reports.md#the-lamp-writes-back) · [Resident bench](Bench.html).

Can the lamp send its own receipt for a blink lasting a single simulation step? The circuit can establish something precise under the model. **The intended driver went high and the pickup at the named lamp saw a rise followed by a fall during this observation window.** That conclusion depends on the pickup covering the right emitter, resolving the pulse, and the return link delivering this lamp’s report.

## Catch the short one

Choose **One step**. The registered output at lamp A rises at tick 47. It falls one step later. At +3, the earlier reading finds the driver low. The idealized optical pickup rises at +8 and falls at +9. Its two edge marks survive after the signal goes away. One step is 1/320 of a reader tick in this experiment.

The lamp sends **01 001**. The first two bits say only driver A went high. The other three say the pickup at A saw a complete flash. The reader saved the destination when it made the request. A later name cannot move that request.

Now choose **Wrong lamp**. The request, grant, driver and pulse length stay the same. Pickup B sees the flash. The lamp sends **01 010**. PECAN receives a valid report and refuses to count it as the requested blink. Select **Reveal names** to see which piece of evidence distinguishes the two histories.

## What the five bits mean

| First two bits | Driver evidence |
|---|---|
| 00 | Neither output rose |
| 01 | A rose |
| 10 | B rose |
| 11 | Both rose |

| Last three bits | Pickup evidence |
|---|---|
| 000 | No recorded crossing |
| 001 | A rose and fell once |
| 010 | B rose and fell once |
| 011 | Both pickups responded |
| 100 | Incomplete or still high |
| 101 | Repeated rise |
| 110 | Activity already present before the request |
| 111 | The two snapshots disagree |

A changing report takes precedence. Otherwise prior activity, repeated rises, both pickups and incomplete activity take precedence over a clean completion. Only 01001 for A and 10010 for B can match the saved request. A returned zero is a report. A missing report leaves the result unknown. The five bits do not encode pulse width. The timeline is separate bench instrumentation.

## Hardware path

~~~text
PECAN request and selected lamp ────────────────────────► saved name
           │                                                 │
           ▼                                                 │
    original lamp gate ──► output A or B ──► light ──► pickup A or B
                                │                            │
                            rise marks                 rise, fall, repeat
                                └────────► five facts ◄──────┘
                                               │
                               report, inverted copy ──────► comparison
                                     ◄────────────────────── flip and ack
~~~

Each lamp has independent driver and pickup pins. The [edge registers](gleam_receipt.sv) are sensitive to the pickup’s transitions rather than relying on a periodic reading of the level. A test fixture separates the drive, emitted light and pickup. Only the driver and pickup pins reach the observation circuit. The fixture’s light history never enters it. The return cannot vote, create a grant, change a recipient or operate either output.

| Tick | Normal transaction |
|---:|---|
| 47 | Save the requested name and check for earlier activity. The original lamp circuit decides independently. |
| 49 | Save the observed driver and pickup evidence. |
| 50 | Compare a fresh reading. Mark a difference as unresolved. Offer the saved word. |
| 51 | PECAN reads the five data bits and their odd parity bit. It asks the sender to invert all six bits. |
| 52 | Accept an exact inverse with valid parity, compare with the original name and acknowledge receipt. |
| 53 | The sender sees the acknowledgment and retires the offer. |

The normal fixture gives each data and flip leg 40 simulation steps of travel. The observation circuit uses the local clock schedule. A constant word cannot satisfy both reads. A missing second reading or a changed bit gives a rejected reply. A lost acknowledgment leaves the sender holding the report, with a single committed record at the reader. The two endpoints are single-use until a shared reset. The record is volatile. The return link has six data/check lines, a ready level and two reverse controls. Five data bits describe the result. They are only part of the hardware cost.

## Measurements

- Across the 1,516 [earlier schedules](atlamp.md), all original controller and driver observations were preserved. Of 704 requests, 700 returned reports. The driver started 340 times. The reader confirmed 336 completed matching blinks. In the four remaining starts the reporting clock froze. There were 364 reports with no driver start.
- The ideal pickups recovered **16 of 16 one-step starts**, including the one-step examples in the timing sweep. They also recovered all 22 starts missed by the prior +3 reading. Those groups overlap. Twelve of the 22 were in the earlier contact sweep alone.
- A separate 204-case timing grid varied the pulse width and pickup filter. Both lamps passed every tested width longer than the filter setting. Overall, 142 passed and 62 were too short. With a two-step filter, a one-step flash left no pickup record. No physical minimum follows from the ideal case.
- In 68 further directed trials, both recipients saw dead bulbs, crossed leads, lost reports and other controls. The lamp could report the right name after an extra tick of delay. If evidence first arrived between the two snapshots, it reported a change. Signals arriving after both snapshots fell outside the report.

The full circuit used 136 volatile flip-flops in each mapping, up from 108. The 28 extra positions include eight event marks. Two mapping orders used 1,301 and 1,334 cells with library areas 2014.152 and 2037.560. The clean blink timing stayed unchanged. These counts exclude optical sensors, wiring, analog thresholds, clock conditioning and physical timing.

## Unresolved

**Dead bulb** and **Blocked view** produce exactly the same observations at the circuit. **False pickup** and **One step** also agree at the pins, even though the modeled lamp is dark in the first case. These are limits on what the evidence establishes.

**Stale word** fails the inversion check. **Old exchange** substitutes a whole valid exchange with matching timing. It can still produce a false match. The check establishes consistency within a trusted, isolated return path. It cannot authenticate the lamp or establish freshness across resets. A missing clock or power cut can also prevent the return.

A physical implementation needs measured detector response, minimum electrical pulse width, isolation from other light, reset timing and safe transfer between asynchronous edge marks and the reader clock. Receipt of a blink says nothing about whether a person saw it.
