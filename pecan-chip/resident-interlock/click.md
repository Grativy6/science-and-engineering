# At the Click

[Try the experiment](At-the-Click.html) · [Resident bench](Bench.html) · [Previous reader](When-You-Press.html) · [Evidence](reports.md#at-the-click)

Can PECAN remember which card was showing when a button went down entirely between clock ticks? This experiment concerns the proposed hardware itself. Its inputs stand for a conditioned button, a panel readback and other local contacts. It makes no assumption that later software could reconstruct a missed observation.

**The button clocks a small register of its own.** On the first rising edge, that register takes all six panel bits directly from the sensor. It can retain a blank, a valid card or even several lamps at once. The ordinary clock reads the result later. A second contact closes the opportunity and leaves the first record intact.

## The smallest revealing pair

On **Wrong card** the reader asks for A. The panel reports B when the person presses, halfway from tick 25 to 26. By 26 it reports A again. The previous local-clock test cannot distinguish this from a correct press on A. This difference is in the readback. The requested output is A throughout.

| Observed event | First-edge circuit | Next-clock control |
|---|---|---|
| Press at 25.50 | Captures B | Waits |
| Local tick 26 | First ready stage. Reader sees A and a high button | Captures A |
| After tick 27 | B available for inspection | Still transferring |
| First possible write at 28 | Refused | Waits one more step |
| End | No marks and no blink | Four marks and a blink at 45 |

On **Quick tap** the button returns low before 26. The first-edge circuit still reports B. The clocked reader has no sampled press to process and cannot spend the grant. A receipt and authority to act are separate signals.

## What changed

~~~text
  conditioned button ──► first-edge register ◄── six independent panel bits
                          │               │
                      held data     ready flag → two local stages
                          └───────────────┴────► owner observation
                                             └► veto before first mark

  E4 request → ordinary panel review → provisional press → seven-cell grant → last veto → lamp
~~~

- [The register](click_capture.sv) takes the first panel word plus quality and agreement at contact. The six-bit code has 64 possible raw inputs. Exact recovery of every raw input needs at least six bits. A separate ready flag distinguishes a recorded zero from no record. This is a lower bound for the raw data alone.
- A two-stage synchronizer transfers the ready level. The payload stays frozen until the session resets. A third stage tests an extra cycle of transfer latency. An asynchronous second-contact indication may veto through panel health. It cannot generate a vote.
- [The installed reader](click_root.py) reuses the previous button review and both existing deadlines. It intersects programming readiness with the captured match, validity, correct action, same live card and absence of a duplicate. It can therefore decline to issue a mark. The original reader can register a provisional press before the snapshot arrives. That internal event is insufficient for spending or release.
- A revoked or interrupted authorization can leave marks while the lamp stays dark. A reset destroys the volatile click. Persistent evidence of the intended recipient still belongs to the separate seven-cell bank.

## What it cost

| Matched version | Local registers | Button registers | Total cells in two orders | Library area |
|---|---:|---:|---:|---:|
| Same reader without capture | 59 | 0 | 792 / 800 | 1106.028 / 1114.540 |
| Poll on local clock | 70 | 0 | 892 / 850 | 1262.170 / 1222.270 |
| Capture at the edge | 61 | 10 | 817 / 886 | 1193.276 / 1255.786 |
| Third transfer stage | 62 | 10 | 810 / 860 | 1188.754 / 1241.156 |

The two orders optimize the same circuits differently. Use the matched baseline here for area. The comparisons include registers within cell totals. The normal reader samples a good press at 26, issues the first mark at 28 and starts at 44. The third transfer stage moves those last two events to 29 and 45. Neither clock counts nor the gate mappings measure elapsed silicon time. No price includes the physical bank, clock conditioning, button circuit, panel sensors, driver, actual model, power or layout.

## Verification

The [event-order monitor](click_monitor.sv) checks exact first capture across arbitrary sequences of separate local edges, contact changes and resets with stable sampled inputs. A [second proof](click_proof.py) checks the write condition on the connected circuit for an arbitrary state. It found an inconsistent initial flag combination in the first version. A direct check of the saved validity and legal card at the write port repaired that case. The passing proof does not imply tolerance to arbitrary physical failures.

[Stimuli](click_run.py) · [Clocked test](click_trial.svh) · [Gate analysis](click_price.py) · [Checks and viewer](click_results.py). Use `python3 -B replay.py --lab click` for the saved evidence. See the [replay instructions](README.md#replay) to recompile.

## Unresolved

A person sees the panel. The chip sees its sensor. **False report** models an incorrect sensor whose electrical history is identical to a clean press. Digital logic alone cannot recover the difference. A real implementation also needs a conditioned button, a defined setup and hold interval for the panel word, reset release timing, bounded data skew, isolation and evidence that the sensor represents the displayed card. The validity line is an explicit input. The experiment does not detect its own metastability or guarantee a measurement at an exact analog tie.
