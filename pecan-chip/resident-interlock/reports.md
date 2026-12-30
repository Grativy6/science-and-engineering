# How to read the evidence

[Bench](Bench.html) · [Index of experiments](MAP.md) · [Replay instructions](README.md#replay) · [Files by digest](evidence.sha256)

## What is being tested

Each experiment isolates a decision made by a proposed hardware gate. Synthetic inputs make it possible to change a single signal while holding the rest of the history fixed. These checks concern the design of that gate. No deployed operating system, software service or external device is under test.

All viewers use recorded circuit or computation results. A comparison of finite schedules applies to those schedules. An inductive proof covers the transitions and assumptions of its specific monitor. A successful hardware implementation needs separate measurements of analog timing, power loss, display accuracy, memory retention and actuator behavior.

## Public test inputs

The resident can use a tiny local policy or emit the [public question protocol](../../ember-core/may-i-ask/README.md). The question symbols are 1 through 12 followed by zero and a separate halt. The displayed example reads “Would you like a hint?” The [two independent desk examples](../../ember-core/two-desks/signals.json) supply the first four local and remote decisions. The other input streams in [the generator](writer_run.py) are deterministic illustrations. Frequencies within that suite have no interpretation as model accuracy.

The public diagnostic writer uses input IDs 100 and 101. Its first successful output has ID 1. Reusing ID 1 as the prompt also fed a fresh cue into the next calculation. That version repeated symbols and failed its end-to-end test. Keeping the prompt and reply symbols separate restored the intended one-shot calculation. The public comparisons were built with the alternative vocabulary and measured again. No training corpus, checkpoint, private prompts or records from other workspaces are needed.

## Read the results in order

- The load protocol requires all four transfers. Omitting a zero can give the same final byte with a different write history. A model also needs its queued decisions reset. [The Old Echo](echo.md) shows why one shared validity bit can revive a stale request.
- The role, address and button gates test the exact action and recipient. The later feedback and timing checks distinguish the panel’s observed response from its command and from an earlier response. [This Sample](stamp.md) gives the assumed maximum delay.
- The writer controller releases 220 questions in a test suite where the stale-state control also releases 220. The matched trials locate 26 wrong starts and 26 lost starts. [One Borrowed Piece](writer.md) covers the public comparison. The [diagnostic engine](bank_joint.py) supplies synthetic coefficients to the existing calculation schedule.
- A valid grant update can outlive an interrupted release. [Before the Blink](storage.md) compares 1,632 power-cut and retry histories. [What Has to Stay](anchor.md) tests 128 placements. Five well-placed positions block reopening for the two fixed words. All seven let the owner also rule out an unused slot and remove the detachable write lines.
- [One Last Edge](edge.md) detects 40 extra simulated transitions missed by sampling settled outputs. [When You Press](press.md) handles a pause during approval without adding a flip-flop. A panel change that goes away between all local clock edges remains outside the sampled guarantee.

## Replay records

Use the exact relative name after a hash in the [record index](evidence.sha256) with `--show`. The numbered directories are evidence identifiers, independent of the ordering in the viewer. They contain text, numeric results and the generated monitors needed by the checks.

| Prefix inside the archive | Purpose |
|---|---|
| still/verified, lab/interlock-01 | Identity comparisons and loader timelines |
| lab/echo-01, lab/echo-02 | Original state tests, replay, inductive results |
| lab/scope-01, lab/cue-01, lab/preview-01 | Address, role and card selection |
| lab/feedback-01, lab/stamp-01, lab/offer-01, lab/labels-01 | Panel, age, veto and names |
| lab/frame-01, lab/banks-01, lab/use-01, lab/post-01 | Public writer, memory and event conditions |
| lab/bell-01, lab/ink-01, lab/store-01, lab/seven-01 | Local proposal and retained evidence |
| lab/ceiling-01, lab/stopped-01, lab/edge-01 | Two timing limits, stopped clocks and registered outlet |
| lab/anchor-01, lab/press-01 | Placement and local approval |
| lab/click-01 | First contact, quality, repeated contacts and transfer timing |
| lab/light-01 | Three sensor returns, wiring, timing histories and mapped logic |
| lab/settle-01 | Pre-press agreement, delayed acceptance and continuing veto |
| lab/gap-01 | Panel memory, continuous and windowed return paths, mapped comparisons |
| lab/pilot-01 | Wire tests, late input faults, paired clocks, proofs and mapped gates |
| lab/rails-01 | Two-wire decisions, delayed signals, matching inputs, proofs and gate counts |
| lab/catchup-01 | One extra frame, old versus fresh samples, late stops and timing sweeps |
| lab/atlamp-01 | Local veto, transitions, interruptions, stopped clocks and mapped drivers |
| lab/gleam-01 | Optical pickup edges, receipt handoff, filter sweeps, formal checks and mapping |
| lab/lampname-01 | Pinned module keys, signed statements, two equal-input controls, receipt decisions and cell counts |
| lab/socket-01 | Owner appointments, old and new turn records, checker, cell maps and MOS switch levels |

## At the Click

[Try a press](At-the-Click.html) · [Circuit and assumptions](click.md) · [Test schedule](click_run.py) · [Formal checks](click_proof.py) · [Mapping](click_price.py)

The [capture register](click_capture.sv) records the first six-bit return. Across 64 raw patterns, five subcycle offsets and both recipients, it kept every one of the 640 short taps. Those taps alone authorized no lamp. Another 640 held contacts and 32 additional histories cover mismatches, repeats, loss of supervision and late stops. Each of six variants ran all 1,312 histories.

Trace 264 holds the button on B while A was requested. Trace 328 releases it before the next local tick. Compare the lines beginning with “end 264” or “end 328” in `lab/click-01/verified/first.txt` and `lab/click-01/verified/poll.txt`. Times are in twentieths of the local period. Use `python3 -B replay.py --show lab/click-01/guard/first-0.txt` to read the first induction result.

Two inductive results check the event recorder with separate, stable edges. Eight witnesses include positive and deliberately weakened versions. A single-step proof checks a necessary condition at the write port. Each of six mapped replays checked 17,870 detailed samples and every final disposition. The model cannot resolve a coincident analog transition or certify a sensor. The click is volatile.

## The Light Itself

[Viewer](The-Light-Itself.html) · [Gate](light_capture.sv) · [Setup](light_fixture.svh) · [Controls](light_run.py) · [Delays](light_delay.py) · [Proofs](light_proof.py) · [Synthesis](light_price.py)

The simulated panel has six independent light positions. Only the fixture knows the emitted pattern. Two valid truthful reports suffice to identify all 64 patterns when the three sources are independent. The strict rule additionally requires unanimity to spend. The 1,280 single-fault grid runs and 44 directed histories were repeated on six variants. Four mapped runs agreed on 80,772 noninitial bus readings each.

Compare histories 1 and 5 in `lab/light-01/trials/all.txt`. The first two readings agree between histories while the third resolves what was lit. In history 6, a single optical source is connected twice. A label change cannot create independent evidence. The fourteen separate delay histories per policy show why unanimous agreement may still be stale.

The inductive check covers stable events in either order, with no analog ties. Separate symbolic checks cover the whole-word voter and a necessary condition on grant writes. Run `python3 -B replay.py --show lab/light-01/proofs/order-0.txt` for the event result. No physical timing bound is inferred from a slot value in the viewer.

## Hold the Light

[Try the viewer](Hold-the-Light.html) · [Timing contract](settle.md) · [Gate](settle_guard.sv) · [Assembly](settle_root.py) · [Drive signals](settle_run.py) · [Proofs](settle_proof.py) · [Mapping](settle_price.py)

All eight variants ran 1,766 histories. The 840 wrong-light schedules produced 192 releases on the earlier controller, 30 when checking only before the press, and zero on the selected two-sided check. The remaining histories cover 480 startups, 228 deadline cases, 170 later flashes and 48 directed examples. Two sensors can report different times even when tested on the same click. Waiting cannot recover a flash that no channel reports.

Use `python3 -B replay.py --show lab/settle-01/checked/order-0-0.txt` for the event-order invariant. The single-step port check and ten witnesses are distinct from that induction. Eight mapped replays each matched 122,734 noninitial status readings. The sensor assumptions and one-period interval argument are in the guide. The times are relative model slots.

## Across the Gap

[Viewer](Across-the-Gap.html) · [Circuit contract](gap.md) · [Panel](gap_panel.sv) · [Return model](gap_fixture.svh) · [Trials](gap_run.py) · [Window timing](gap_burst.py) · [Proofs](gap_proof.py) · [Mapping](gap_price.py)

Each of nine circuits ran 2,892 histories. There were 1,140 short disturbances observed before the six-slot filter. Moving the latch ahead of the filter blocked all 1,140. A change after the final pickup left the reader’s history unchanged in all 912 downstream controls. A second experiment varied the return duty cycle over 260 trials. The four-slot result depends on the modeled 2.5-slot delay and phase. It is not a specification for a physical cable.

Inspect `lab/gap-01/run/panel.txt` and `lab/gap-01/run/after.txt`. Runs 0 and 1 have the same three ordinary reports. The earlier pickup sees the difference. In run 4 the fixture sees a change after every pickup. In run 14 the panel drops the signal but the receiver still sees high. Divide the falling times in the last two fields of the line record by 320 to get ticks. A missing event uses −1.

Two inductive sender results and two single-step reader checks have separate scopes. See `python3 -B replay.py --show lab/gap-01/proofs/event-0-0.txt` and [the panel monitor](gap_order.sv). Eight mapped runs reproduced 214,202 noninitial bus samples apiece. The proofs assume the declared observation paths and an eligible arm.

## Say No First

[Viewer](Say-No-First.html) · [Design](pilot.md) · [Two endpoints](pilot_link.sv) · [Trial definitions](pilot_run.py) · [Clock pairs](pilot_pair.py) · [Formal checks](pilot_proof.py) · [Mapping](pilot_price.py)

Each version ran 1,084 trials for two recipients. Read `lab/pilot-01/runs/results.json` with `python3 -B replay.py --show lab/pilot-01/runs/results.json`. Runs 0, 1 and 2 give clean, veto and veto plus high. Runs 18 and 19 force high and low on the last edge. In run 8 the signal is already wrong before encoding. Divide slot times by 20 for ticks. A negative time means the event was absent. See the [signal order](pilot_run.py) for the detailed rows.

The eight additional direct-link runs in `lab/pilot-01/twins/pair.txt` compare a real veto on a healthy path with a high fault on an otherwise good panel. Both refuse at 46. With clocks running, the broken line fails at 46.25. Stopping both link clocks keeps that test from taking place.

Three inductive checks compare link behavior to an independent schedule. Two single-step checks cover the installed low and middle readers. Ten bounded witnesses and three deliberately falsified assertions check the controls. The latter are the expected SAT models in `port-1-1`, `port-2-2` and `port-3-3`. Eight cell mappings reproduced 290,110 noninitial bus samples each. The middle symbol assumes an external voltage window.

## Opposite Day

[Viewer](Opposite-Day.html) · [Decision rule](rails.md) · [Endpoints](rails_link.sv) · [Cases](rails_run.py) · [Monitor](rails_monitor.sv) · [Proofs](rails_proof.py) · [Mapping](rails_price.py)

Each of three readers ran 766 schedules. Inspect `python3 -B replay.py --show lab/rails-01/run/summary.json`. In run 165, A sticks high while a real stop is arriving. The live reader blocks 11. The delayed guard sees A high and consults its old alarm. Both raise the alarm on the edge, but the delayed guard also starts the lamp. The next test at tick 46.25 identifies A. Each time unit in the logs is 0.05 tick.

The 168 direct vetoes assume the underlying stop has reached both inputs. None slipped through the live check. The separate travel sweep deliberately violates that assumption. A 0.125-tick wire delay and a stuck partner can leave both old approval bits visible. The 24 missed stops in 224 travel cases are counts over this chosen grid.

One inductive monitor checks an aligned digital link and two single-step checks cover the installed live and plain readers. Seven bounded witnesses and two intentionally false assertions exercise the controls. The FAIL labels for `port-1-1` and `port-0-2` are expected. All six gate mappings reproduced 267,336 noninitial bus samples each.

## Wait for Both

[Viewer](Wait-for-Both.html) · [Circuit and timing limits](catchup.md) · [Guard](catchup_guard.sv) · [Main trials](catchup_run.py) · [Extra onset times](catchup_onset.py) · [Monitor](catchup_monitor.sv) · [Proofs](catchup_proof.py) · [Mapping](catchup_price.py)

The five readers each ran 2,066 schedules. Check `python3 -B replay.py --show lab/catchup-01/trials/summary.json`. Run 1 moves a stop through a slow B input. Run 3 moves the fault and stop to the new decision. Run 8 freezes the link. Divide time slots by 20 to read ticks. The original 320 travel outcomes match [Opposite Day](rails.md).

The fresh reader blocked all 224 stops through the original deadline. Reusing the first answer one tick later still let 24 through. Moving both the fault and the veto to the new deadline reproduced 24 misses on the fresh reader too. The separate 252-case sweep in `lab/catchup-01/onset` tests faults arriving between the two decisions.

Two inductive checks and two installed decision checks have different timing assumptions. Seven bounded witnesses and two intentionally false assertions cover the controls. The FAIL labels for `port-2-1` and `port-0-2` are expected. Ten cell mappings each reproduced 578,484 noninitial packed samples. The modeled link delay and local clock assumptions are separate from physical measurements.

## At the Lamp

[Viewer](At-the-Lamp.html) · [Design](atlamp.md) · [Gate](atlamp_gate.sv) · [Probe](atlamp_probe.svh) · [Trials](atlamp_run.py) · [Monitor](atlamp_monitor.sv) · [Proofs](atlamp_proof.py) · [Mapping](atlamp_price.py)

Four drivers ran 1,516 schedules each. See `python3 -B replay.py --show lab/atlamp-01/runs/summary.json`. In `lab/atlamp-01/runs/held.txt`, run 1 observes the withdrawal beside the lamp. Run 2 has only the two remote signals, run 3 forwards the withdrawal over an extra delayed path. The 224 old schedules still generate 24 requests. A timely local stop blocks all of them.

The contact and light rows give the trial, time relative to tick 47 in steps of 1/320 tick and new logic value. Run 5 rises at step 0 and falls at +1, before the +3 sample. These records describe the electrical output. No optical observation was used.

One induction checks the local veto and two one-step checks examine the installed decision. Seven bounded witnesses and two deliberately false assertions exercise the controls. The FAIL labels in `port-1-1` and `port-0-2` are expected. All eight mappings reproduced the driver transitions and 424,484 noninitial samples per mapping.

## The Lamp Writes Back

[Viewer](The-Lamp-Writes-Back.html) · [Design](gleam.md) · [Sender and reader](gleam_receipt.sv) · [Optical fixture](gleam_fixture.svh) · [Trial definitions](gleam_run.py) · [Monitors](gleam_monitor.sv) · [Checks](gleam_proof.py) · [Mapping](gleam_price.py)

Read `python3 -B replay.py --show lab/gleam-01/trials/summary.json`. Of 1,788 runs, 1,516 reproduce the previous experiment with a separate observation path. Ideal pickups caught all 16 one-step starts. A further 204 trials vary the sensor filter and pulse width. The remaining 68 are directed controls for the two recipients.

In `lab/gleam-01/trials/output.txt` the light, face and saw rows give transitions on the driver, emitter and pickup. Each step is 1/320 of a tick relative to tick 47. Compare runs 0 and 2 for the same electrical pulse with different destinations. Runs 1 and 4 produce the same report for a dark emitter and a blocked pickup. Run 7 substitutes a misleading observation. Old exchange tests the response when an entire prior reply reappears. These are explicit limits on interpreting the five bits.

Three inductive checks cover ordered edge marks, reply handling and a fixed observation window with arbitrary pickup patterns. Nine witnesses exercise those checks. Both cell mappings reproduce the full receipt histories and 500,644 packed samples. No physical sensor response time or permanent storage was measured.

## Signed at the Lamp

[Viewer](Signed-at-the-Lamp.html) · [Design](lampname.md) · [Observation ports and checker](lampname.sv) · [Signing fixture](lampname_keys.py) · [Delivery controls](lampname_delivery.py) · [Proofs](lampname_proof.py) · [Mapping](lampname_price.py)

The lab reproduces the 1,788 earlier histories, adds two identical-input comparisons and verifies 1,932 module signatures plus two replacement signatures. See `python3 -B replay.py --show lab/lampname-01/delivery/checked.json`. The public enrollment maps two fixed names to separate keys. The signing test generated its private material in memory. Only public records are included.

There are 1,824 receipt scenarios over 8,310 clocked rows. Two inductions and seven witnesses cover the identity ports and consumer under a trusted verified-input assumption. Three digital mappings reproduce the readouts. The full hardware replay also creates temporary new keys and challenges and checks that decisions match. Signing, verification and physical key custody are separate from the synthesized gates. A misleading sensor can still cause a genuine mistaken report.

## Same Socket

[View](Same-Socket.html) · [Design](socketlab.md) · [History](socketlab_history.py) · [Handoff](socketlab.sv) · [Checks](socketlab_run.py) · [Monitor](socketlab_monitor.sv) · [Cells](socketlab_hardware.py) · [Switches](socketlab_cmos.sv)

Verify the original 1,932 signed reports and a fresh nine-turn example. Turn four retains a partial observation from B. One owner instruction closes that turn and enrolls a replacement for A. The new lamp can sign the same message bytes, but its signature does not fit the old enrollment. The saved checkpoint is a trust assumption. The record contains no private keys.

Inspect `python3 -B replay.py --show lab/socket-01/rtl/counts.json`. There are 529 schedules, 2,151 clocked rows, one inductive check and six witnesses. All eight selector input combinations agree at the switch, logic and mapped cell levels. The full replay uses fresh keys and compares the resulting decisions.

## One Tile

[Three layouts](../tiny-tapeout/README.md) and [saved builds](../tiny-tapeout/records/README.md). Five versions match over 36,666 output cycles each. Three larger station builds agree at 504 readbacks. Static timing uses different clocks for the two exercises. All three require further physical checks before any tapeout.

## Room for Ember

[Gate evidence](../room-for-ember/records/README.md). Four builds agreed on 74,926 cycles. The viewer uses 1,020 measured digital replays. The public resident label can be the same on many copies.

## Two Nametags

[Run records](../two-nametags/records/README.md). Two fixed layouts and a common reader each passed two placement trials. Identical masks share their fixed name. A factory ID on an attached part travels with that part.

## Anyone Else?

[Reader results](../anyone-else/records/README.md). A two-speaker relay can yield a third name. The opposite-halves rule prevents that through two handoffs. A symbolic check finds a three-handoff counterexample.

## The Third Handoff

[Run records](../third-handoff/records/README.md). All 9,984 ordered schedules through three changes preserve a contributor or cause refusal. Cedar and Pine exhibit the four-change limit.

## The Fourth Handoff

[Run records](../fourth-handoff/records/README.md). All 72,914 ordered schedules through four changes preserve a contributor or cause refusal. Hazel and Willow can produce Birch on the fifth change.

## Every Handoff

[Checks](../every-handoff/records/README.md) cover all 33,554,432 selections on each of two pairs. The polynomial proof covers all names under the whole-mark rule. A split on the last mark can produce Birch.

## All Five

[Tests](../all-five/records/README.md) compare receiver-only observations with the actual switch. The monitored switch blocks all four ways to form false Birch. A downstream split outside the observed boundary can remain invisible.

## The Far End

[Checks](../the-far-end/records/README.md) compare four observation methods across 7,767 trials. The receiver checks delivered bytes, seven test patterns or digitized levels. An identical observation still passes.

## A Little Static

[Signals and comparisons](../a-little-static/records/README.md). Three four-level designs replay 7,778 frames each. A missed crossing and a changed serial are different outcomes.

## One Bit In

[Clocked handoffs](../one-bit-in/records/README.md). Two fixed resident programs share a one-bit proposal interface. A later approval and a current slot remain necessary.

## Made This Turn

[Clocked comparisons](../made-this-turn/records/README.md) distinguish late deliveries from fresh local offers. Identical levels at capture remain indistinguishable.

## At Retirement

[Clocked comparisons](../at-retirement/records/README.md) cover 26 programs, 234 execution edges, a complete first-word comparison and a bounded control proof. A request still needs an independent grant.

## Still No

[Clocked comparisons](../still-no/records/README.md) follow 20 synthetic retirements, two standing refusals and one explicit reopening. The public replay checks the saved control inputs.

## Your Key

[Recorded checks](../your-key/records/README.md) cover six synthetic cases. The simulated owner grants one review. The lamp grant stays off throughout.

## On the Die

[Synthetic checks](../on-the-die/records/README.md) run 35 cases through a processor executing the verification ROM. A verified signature can still be refused. The lamp grant remains low.

## Before the Tap

[Panel trials](../before-the-tap/records/README.md) cover 32 cases. A mismatch on the last pixel kept the challenge closed. A veto on the review edge could still withhold a verified request.

## The Telltale Pixel

[Scan trials](../telltale-pixel/records/README.md) used six cards. With one change, 20 starting rows prevented a scan from matching a third card. Two changes can defeat that result. The six-read button observer withheld all 930 wrong press cases and 148 of the 186 correct ones under the one-change assumption.

## Unresolved

A grant receipt can say what the gate accepted under its assumed wiring. It cannot establish what a person saw, what a model intended, or what physical action occurred after the signal left the chip.
