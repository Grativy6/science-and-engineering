# Hold the Light

[Try the timing](Hold-the-Light.html) · [Earlier reader](The-Light-Itself.html) · [Resident bench](Bench.html) · [Evidence](reports.md#hold-the-light)

Can PECAN wait long enough for all three sensors to catch up before accepting a press? We kept the original display, button, reader and clock. The new hardware sees the requested card, three readings and their health. It has no signal telling it the actual lamp state or how long that state has lasted.

**The reader waits on both sides of the press.** If all three reports are delayed, a panel can flicker after the ready light comes on. A press at that instant is only a candidate. A later report can cancel it before it spends anything.

## Try this pair

Choose **Last slot**. The request is Blink A. The fixture shows B for one slot starting at the press. The comparison uses the same waiting rule before the press but commits on the first sampled high.

| Local time | Fixture and readbacks | Waiting reader |
|---|---|---|
| 24.05 | A lights | No agreement yet |
| 24.30 | The slowest view reaches A | Begin qualification |
| 25 and 26 | All three still report A | Two rising edges delimit a complete period |
| 26.95 | Button goes down while B lights | All three still report A |
| 27 | A is back, button still high | Store a pending press |
| 27.05 | First late report of B | Immediately invalidate the pending press |
| 28 | All views agree again | No vote, no write and no blink |

The before-only control votes at 27 and blinks at 45. In **Fresh press** the ordinary button goes down at 26.50. PECAN samples it at 27, confirms it at 28, and starts the lamp at 46. The old reader started at 45. The independent grant writer still takes 18 enabled steps in a clean transaction.

## What counts as settled?

1. Require a valid panel, healthy supervision, independent optical paths and exact agreement on the same legal card. Keep separate two-edge histories for A and B. An observed interruption clears the relevant history even if it recovers before the next rising edge. Count two agreeing rising edges so the device has actually covered a whole period.
2. Capture readiness on the **physical rising contact**. A button held from before readiness cannot become a later press. An early attempt needs a fresh offer. A short tap remains observable on the first-edge recorder, but never authorizes a blink by itself.
3. Sample a timely high on an enabled step. Confirm on the next enabled opportunity only if the immediately following local tick is enabled, the review is still armed and all checks held throughout. The user can release after the first high sample. A repeated contact vetoes the offer.
4. Keep monitoring during retirement. A late disagreement can block the first write, stop a partially written grant or prevent release. The one-way marks cannot be taken back. A physical change too late for any sensor cannot be recalled by this circuit.

The existing eight-local-sample review still ends at 31 in the fixture. A contact at 29.95 can be accepted on 31. One at 30.05 is too late. The earlier post-vote ceilings remain 25 enabled steps and 31 local intervals. We traded one local decision tick for a stronger observation. We did not reset either deadline on a stall.

## Why this covers an interval of real light under a stated model

Write P for the local period and p for the button transition. Two prior edges plus uninterrupted agreement cover at least the interval from p−P through p. The pending step holds the decision until at least p+P. Agreement on the same sensed card has then spanned the whole interval from p−P to p+P. This assertion uses the modeled asynchronous interruption path and a running clock.

Suppose at least one of the three views is a faithful delayed copy of the actual lamp pattern, with a fixed transport delay d between zero and P. Every actual light value at a time u from p−P through p is seen by that channel at u+d. All those observation times are inside the checked interval. Hence the requested card was continuously lit over that preceding period. If **each** sensor meets the same bound, all have had time to reflect that display by the press. This is a sufficient condition. The hardware cannot measure its own worst delay from agreement alone.

The example clock is 20 arbitrary slots. The ordinary delays are 1, 3 and 5. The rule conservatively waits a full clock period of reports before arming. It can take between one and almost two clock periods after the last sensor agrees, depending on alignment with the clock. The simulated slots are a way to describe input changes. The proposed gate uses no faster clock.

## Measured costs and decisions

| Matched boundary | Flip-flops | Mapped cells, two orders | Research library area |
|---|---:|---:|---:|
| Three-view reader | 87 | 994 / 1,006 | 1453.424 / 1460.872 |
| Wait and keep watching | 93 | 1,049 / 1,065 | 1540.406 / 1555.302 |

The six extra registers are four for the A/B histories, one for the fresh contact and one for the sampled candidate. The selected maps also expose settled and pending status. Registers are included within the cell count. Physical sensors, clocks, conditioning, display, retained memory, model weights, wiring and timing closure are outside it. No physical timing or area minimum is claimed.

The previous gate allowed 192 starts on 840 wrong-light contacts. Waiting only beforehand allowed 30. Monitoring only at clock edges allowed 174. The selected version allowed zero and accepted all 320 timely startup examples. These are selected scenarios. [The comparison tables and failures](reports.md#hold-the-light) also cover the 160 held early attempts, 228 deadline positions, 170 late flashes and 48 directed histories.

## Unresolved

**All miss** gives exactly the clean input history to the reader. The simulated light is different. The gate starts the wrong blink. With **Reports delayed 35 slots** the assumed bound fails, and a wrong vote can occur even though later evidence stops the first write. A direct light measurement at the press and uninterrupted truth up to physical actuation are different guarantees.

Real hardware needs a measured minimum detectable flash width, a worst-case delay bound, a trustworthy panel and timebase, qualified fast-clear wiring and reset recovery timing. Digital event ordering assumes stable signals around edges. It does not resolve metastability, a simultaneous analog tie or the owner's perception.
