# Wait for Both

[Play](Wait-for-Both.html) · [Opposite Day](rails.md) · [Test record](reports.md#wait-for-both) · [Bench](Bench.html)

Can PECAN give the remaining good wire time to deliver a stop before the lamp blinks? **Yes, if we specify which stops must arrive by the decision and bound the delay.** On this bench the panel remembers a veto. PECAN can wait for the next complete link frame and read the two wires again. The original grant stays spent.

## Try Slow B

At tick 46 the panel switches from 10 to 01. A sticks high. B takes 0.125 tick to change. The first receiver reading is a perfectly plausible 10. Three otherwise identical readers have different outcomes.

| Reader | At 46 | At 47 | Result |
|---|---|---|---|
| Immediate | Sees 10 and acts | Already acted | Blink at 46 |
| Saved yes | Saves its first approval | Reuses that approval even though the link has failed | Blink at 47 |
| Fresh read | Holds the original turn | Checks the new pair and the alarm | Lamp stays off |

There are two reasons the fresh read works on this example. At 46.25 the first test asks A to go low, and A misses. At 47 the working B has also brought the stop through. The pins read 11. The plain pair control skips all diagnostic symbols and still blocks the original Slow B case. A delivered veto alone is enough.

Use **During the wait** for a different case. The panel briefly sees a change at 46.35. Its local memory holds the stop even though the contact recovers. No wire fails any test. The second decision reads 01 and the lamp stays off.

## What changed inside PECAN

The [guard](catchup_guard.sv) and [integration](catchup_root.py) hold the existing verification state across one reader interval. There is one owner press, one vote and one set of writes. There is no second token to spend. The registered lamp still uses its original output circuit and the reference timer keeps counting.

| Time | What happens |
|---|---|
| 26.5 and 28 | The owner presses and the reader accepts the vote. |
| 46 | Sample the first candidate. Hold the decision and suppress its outward action event. A failure here cannot be rescued at 47. |
| 46.25 | Compare the known 01 test with the two pins. |
| 46.50 | Test 10. The receiver toggles a local progress bit on this phase. |
| 46.75 | Let the two data levels settle. |
| 47 | Require the earlier approval, a changed progress bit, a valid frame with both tests passed, a live 10, and all original conditions for this same action. Consume the opportunity. |

Four new flip-flops remember the held phase, the first valid candidate, the local progress bit and its earlier value. Holding the step never pauses the reference timer. A missing reader opportunity, an intervening owner withdrawal, loss of reference or a reset can cancel the blink. The four marks remain in the bank after a veto on this path. On a clean run the lamp starts one tick later with the same recipient and same marks.

Select **Freeze link**. The same 10 sits on the pins at 46 and 47. Repeating the pin comparison alone accepts it. The fresh reader detects that the progress marker never changed. The marker establishes a local clock observation under aligned timing. It cannot vouch for the remote panel or authenticate an untrusted source.

## Moving the stop

Each delayed path takes 0.125 of a reader tick and the experiment moves inputs in 0.05-tick steps. With bounded travel time D, a stop at S reaches the receiving pin by S + D. For a decision at T, allow a separate setup margin M and require S + D + M ≤ T. This calculation assumes a persistent, correctly encoded stop and a known bound on the working path. It applies to the last data interval. Earlier stops must survive the intervening tests in panel memory.

At T = 47 the ideal zero-margin bound is 46.875. The last fully covered grid point is 46.85. At 46.90, a delayed B can be carrying its old zero. If A has just stuck high, the reader still sees 10. The physical outcome of a change exactly at a real sampling edge has not been measured. A direct change at a labeled slot is applied before sampling in this digital model.

One full tick is the next available complete decision frame in this protocol. It is longer than the modeled wire delay. The intervening two test symbols cannot be treated as data. A different schedule could cost less time.

## What the tests say

The original travel sweep covers two recipients, four delay settings, four single-wire faults and seven stop times through 46. All 320 original comparisons, including healthy and after-decision controls, matched the earlier saved observations.

| Reader | Missed stops by 46 / 224 | Stops during the wait missed / 640 | Misses when both move to 47 / 224 |
|---|---:|---:|---:|
| Immediate | 24 | Already acted or refused | No second decision |
| Saved yes | 24 | 320 | 224 |
| Plain live pair | 0 | 24 | 24 |
| Live pair without progress marker | 0 | 0 | 24 |
| Fresh read | **0** | **0** | **24** |

In the middle column one pin sticks at 46. The stop arrives at the panel from 46.05 through 47. Both test symbols precede the new decision. They expose a persistent stuck pin even when the final stop itself would be too late. In the last column the **fault also starts at 47**, after the probes. The blind interval returns. These are controlled grids and the counts overlap across analyses.

Across both fault onsets, none of the 1,536 single-wire cases with the stop at or before 46.85 blinked. The 24 misses with the new fault occur within the last three grid positions. **Move both** and **Clean press** give the same receiver history through the new decision, despite opposite panel states. A later alarm cannot retract light that already left the lamp.

## Two different cutoffs

One more [sweep](catchup_onset.py) moved the fault itself every 0.05 tick from 46 to 47. Keep A stuck high with slow B, or B stuck low with slow A. Both stuck values are consistent with 10. The last revealing test for either is 01 at 46.25. Starting at 46.30, a new fault can pass the other probe.

| Panel stop | Fault at or before 46.25 | Fault at or after 46.30 |
|---|---:|---:|
| 46.85 | 0 blinks / 24 | 0 blinks / 60 |
| 46.90 | 0 blinks / 24 | 60 blinks / 60 |
| 47.00 | 0 blinks / 24 | 60 blinks / 60 |

The first cutoff belongs to the probe schedule. The other belongs to delivery on the working wire. Meeting either condition prevents a false blink in these 252 extra clocked cases. The first bad grid point in either direction depends on the sampling convention. This sweep is separate from the main counts.

## Digital cost

| Version | Flip-flops | Cells in two orders | Library area in two orders |
|---|---:|---:|---:|
| Immediate | 103 | 1,099 / 1,128 | 1653.456 / 1674.736 |
| Saved yes | 105 | 1,161 / 1,129 | 1713.040 / 1681.918 |
| Plain pair | 98 | 1,090 / 1,110 | 1598.660 / 1619.674 |
| No clock check | 105 | 1,093 / 1,144 | 1638.826 / 1702.932 |
| Fresh read | 107 | 1,104 / 1,114 | 1658.244 / 1672.874 |

Both receiver pins, the digital sender and the original grant controller are included. Counts vary with source order. These figures exclude physical wires, drivers, clocks, analog sensing, persistent memory technology and placement. A reader tick is a unit of the model.

## Unresolved

If a veto must work until the physical instant of illumination, an earlier distant sample cannot cover an unbounded travel time. A useful next experiment would put the final veto next to the lamp and measure the much shorter delay that remains. A common wrong input before encoding, both pins forced to 10, clock misalignment, metastability and the ability to sense the actual light are distinct limits. No physical device was used.
