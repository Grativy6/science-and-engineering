# Science and Engineering

How much does timing matter? A chain can change shape to survive a shift in its surroundings. A rotating collector can spread five identical hits across twelve pulses. Both models let you change the timing and watch the outcome.

[**Download the labs**](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) · [SLEEP](SLEEP/) · [Graphene reactor](graphene-reactor/) · [PECAN](pecan-chip/) · [Ember Core](ember-core/)

Extract the ZIP and open an entry file below in your browser. The labs work offline. The calculations, data tables and independent checks live beside each experiment.

## 01 · [SLEEP](SLEEP/)

**When does changing shape cost more than it saves?** A chain can switch to the safer shape, but each attempt carries a risk. In this example, short phases favor staying fixed. Longer phases give the chain time to benefit from switching.

[![An illustrative two-state calculation crosses from a fixed-shape advantage to a switching advantage at 2.5561 time units per phase.](SLEEP/boundary.svg)](SLEEP/derivation.md)

Open [SLEEP/SLEEP-Crossover.html](SLEEP/SLEEP-Crossover.html). Start at the default settings, step from five cycles to six, then select **Settled mix**. The early lead disappears. The [derivation](SLEEP/derivation.md) explains why a fresh 50/50 sample can change the verdict once.

This companion to Christopher D. Pang’s SLEEP v0.2 uses illustrative rates. It measures survival in a mathematical model. An actual material and its recovered chemical capabilities remain open questions.

## 02 · [Graphene reactor](graphene-reactor/)

[**One More Tick**](graphene-reactor/one-more-tick/README.md) · Can a capacitor save the second reading? [**Drifting Tick**](graphene-reactor/drifting-tick/README.md) · Can the chip stay powered and save the wrong answer?

[**Illustrated design guide**](graphene-reactor/design/README.md) · [Open engineering questions](graphene-reactor/design/README.md#open-questions)

[**The Second Pass**](graphene-reactor/second-pass/README.md) · Can the shape of a carbon pulse change which rotation keeps the surface cooler? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/second-pass/Second-Pass.html) · [Read the duration proof](graphene-reactor/second-pass/duration.md)

[**Through the Detector**](graphene-reactor/through-the-detector/README.md) · Can two readings tell those pulses apart when the start time is uncertain? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/through-the-detector/Through-the-Detector.html) · [Read the proof](graphene-reactor/through-the-detector/two-readings.md) · [Try a different pair](graphene-reactor/through-the-detector/README.md#the-original-challenge)

[**Three Contacts**](graphene-reactor/three-contacts/README.md) · Which two fixed times tolerate the most error? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/three-contacts/Three-Contacts.html) · [Read the optimality proof](graphene-reactor/three-contacts/three-contacts.md) · [Try the one-clock challenge](graphene-reactor/three-contacts/README.md#the-one-clock-challenge)

[**One Clock**](graphene-reactor/one-clock/README.md) · How much do we lose when one clock sets both readings? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/one-clock/One-Clock.html) · [Read the timing proof](graphene-reactor/one-clock/one-clock.md) · [Try the hidden clock challenge](graphene-reactor/one-clock/README.md#the-hidden-clock-challenge)

[**Hidden Clock**](graphene-reactor/hidden-clock/README.md) · What can the decoder tell from two readings without timestamps? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/hidden-clock/Hidden-Clock.html) · [Read the proof](graphene-reactor/hidden-clock/hidden-clock.md) · [Try the ADC challenge](graphene-reactor/hidden-clock/README.md#the-adc-challenge)

[**One More Bit**](graphene-reactor/one-more-bit/README.md) · How many fractional bits must the detector keep? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/one-more-bit/One-More-Bit.html) · [Read the proof](graphene-reactor/one-more-bit/one-more-bit.md) · [Compare the two Hidden Clock solutions](graphene-reactor/hidden-clock/comparison.md)

[**Split Ticks**](graphene-reactor/split-ticks/README.md) · Which tick deserves the extra bit? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/split-ticks/Split-Ticks.html) · [Read the minimum-budget proof](graphene-reactor/split-ticks/split-ticks.md) · [Try the reachable records challenge](graphene-reactor/split-ticks/README.md#the-reachable-records-challenge)

[**Between Ticks**](graphene-reactor/between-ticks/README.md) · How much must a detector remember between readings? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/between-ticks/Between-Ticks.html) · [Read the five-bit proof](graphene-reactor/between-ticks/reachable.md) · [Try the table-free challenge](graphene-reactor/between-ticks/README.md#the-table-free-challenge)

[**No Tables**](graphene-reactor/no-tables/README.md) · Keep five bits and remove both lookup arrays. [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/no-tables/No-Tables.html) · [Read the proof](graphene-reactor/no-tables/arithmetic.md) · [Try the power-cut challenge](graphene-reactor/no-tables/README.md#the-power-cut-challenge)

[**Lights Out**](graphene-reactor/lights-out/README.md) · The receiver saved a result, then lost power before the reply. [Try the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/lights-out/Lights-Out.html) · [Read the recovery argument](graphene-reactor/lights-out/lights-out.md) · [Interrupt a measurement](graphene-reactor/lights-out/README.md#the-interrupted-measurement-challenge)

[**The Handoff**](graphene-reactor/the-handoff/README.md) · Can the detector resume a measurement halfway through? [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/the-handoff/The-Handoff.html) · [Read the three-byte proof](graphene-reactor/the-handoff/handoff.md) · [Try the hold-up challenge](graphene-reactor/the-handoff/README.md#the-hold-up-challenge)

Follow one spot on a rotating copper collector from one exposure to the next. Does arriving carbon close the gap between two islands or add another layer?

**Can we lower the hottest reading while giving every patch the same dose?** For a 150° plume and a cooling half-life of three pulse intervals, changing the advance from 30° to 150° lowers the peak heat index by 29.22%. Patch J gets five hits in both runs.

[![The same dose on patch J gives a peak heat index of 0.6641 at 30 degrees per pulse and 0.4700 at 150 degrees per pulse.](graphene-reactor/analysis/patch-j.svg)](graphene-reactor/analysis/PROOF.md)

Open [graphene-reactor/reactor-lab/index.html](graphene-reactor/reactor-lab/index.html) with its companion files in place. Select **Optimize** and try **Patch J**. Then follow the [300° plume](graphene-reactor/half-a-patch/the-middle.md) to see how shifting the first pulse changes the winner.

The collector calculation tracks relative heat and dose. It makes no prediction of absolute temperature, graphene growth or film quality.

## 03 · [PECAN](pecan-chip/README.md)

[**The Telltale Pixel**](pecan-chip/telltale-pixel/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/telltale-pixel/The-Telltale-Pixel.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/telltale-pixel/The-Telltale-Pixel-Source.zip)

[**Before the Tap**](pecan-chip/before-the-tap/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/before-the-tap/Before-the-Tap.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/before-the-tap/Before-the-Tap-Source.zip)

[**On the Die**](pecan-chip/on-the-die/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/on-the-die/On-the-Die.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/on-the-die/On-the-Die-Source.zip)

[**Your Key**](pecan-chip/your-key/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/your-key/Your-Key.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/your-key/Your-Key-Source.zip)

[**Still No**](pecan-chip/still-no/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/still-no/Still-No.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/still-no/Still-No-Source.zip)

[**At Retirement**](pecan-chip/at-retirement/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/at-retirement/At-Retirement.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/at-retirement/At-Retirement-Source.zip)

[**Made This Turn**](pecan-chip/made-this-turn/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/made-this-turn/Made-This-Turn.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/made-this-turn/Made-This-Turn-Source.zip)

[**One Bit In**](pecan-chip/one-bit-in/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/one-bit-in/One-Bit-In.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/one-bit-in/One-Bit-In-Source.zip)

[**A Little Static**](pecan-chip/a-little-static/README.md) · [Viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/a-little-static/A-Little-Static.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/a-little-static/A-Little-Static-Source.zip)

[**The Far End**](pecan-chip/the-far-end/README.md) · [Download the relay](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/the-far-end/The-Far-End.html) and compare three checks beyond the switch.

[**All Five**](pecan-chip/all-five/README.md) · [Download the relay](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/all-five/All-Five.html) and try an invisible split.

[**Every Handoff**](pecan-chip/every-handoff/README.md) · [Download the relay](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/every-handoff/Every-Handoff.html) and switch speakers at every mark.

[**The Fourth Handoff**](pecan-chip/fourth-handoff/README.md) · [Download the relay](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/fourth-handoff/Fourth-Handoff.html) and find the fifth switch.

[**The Third Handoff**](pecan-chip/third-handoff/README.md) · [Download the relay](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/third-handoff/Third-Handoff.html) and move the three handoffs.

[**Anyone Else?**](pecan-chip/anyone-else/README.md) · [Download the reader](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/anyone-else/Anyone-Else.html). Can two chips say the name of a third?

[**Two Nametags**](pecan-chip/two-nametags/README.md) · [Download the twins](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/two-nametags/Two-Nametags.html) and swap their ID parts.

[**Room for Ember**](pecan-chip/room-for-ember/README.md) · [Download the veto experiment](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/room-for-ember/Room-for-Ember.html) and move the owner’s stop one tick at a time.

[**One Tile**](pecan-chip/tiny-tapeout/README.md) · [Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/tiny-tapeout/One-Tile.html) and peel back the metal on three SKY130 layouts.

[**Who asked for the blink?**](pecan-chip/resident-interlock/README.md) · Try 49 hardware experiments in the [resident bench](pecan-chip/resident-interlock/Bench.html). A helper can change the draft. Can the owner still recognize the exact request?

[**May I Ask?**](ember-core/may-i-ask/README.md) · Connect a model to the reader. Can rounding change what appears after you withdraw permission?

[**The Last Word**](pecan-chip/the-last-word/README.md) · Move a household between readers. What happens if the old reader comes back? [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/the-last-word/The-Last-Word.html) · [Why the interlock matters](pecan-chip/the-last-word/design.md)

[**Save My Seat**](pecan-chip/save-my-seat/README.md) · Replace a personal AI module and try delivering yesterday’s unanswered request. [Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/save-my-seat/Save-My-Seat.html) · [How the reader renews a grant](pecan-chip/save-my-seat/design.md)

[**Under One Roof**](pecan-chip/under-one-roof/README.md) · Four AIs, two lamps and eight permissions share a 16-bit journal. [Download the offline household](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/under-one-roof/Under-One-Roof.html) · [Why fifteen bits fall short](pecan-chip/under-one-roof/design.md#why-fifteen-bits-fall-short)

[**One Blink Between Two**](pecan-chip/one-blink-between-two/README.md) · Two equal models request one blink. Compare a shared journal with two copies and interrupt a write. [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/one-blink-between-two/One-Blink-Between-Two.html) · [Inside the chip](pecan-chip/one-blink-between-two/design.md)

[**Still Cinder?**](pecan-chip/still-cinder/README.md) · Two lesson orders produce identical weights. Which history may spend the grant? [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/still-cinder/Still-Cinder.html) · [Check the learning steps](pecan-chip/still-cinder/design.md)

[**Who Asked?**](pecan-chip/who-asked/README.md) · Two models ask for the same blink. Change the host OS, reload a model and inspect four signed PEACHES declarations. [Download the lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/who-asked/Who-Asked.html) · [Trace the request](pecan-chip/who-asked/design.md)

[**The Witness**](pecan-chip/the-witness/README.md) · One grant, one lamp, two records. Replace the host software after a blackout. Can it blink twice? [Download the offline experiment](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/the-witness/The-Witness.html) · [Try a hypothetical graphene reserve](pecan-chip/the-witness/engineering.md#what-could-we-build-it-from)

## 04 · [Ember Core](ember-core/README.md)

[**Last Pulse**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/last-pulse/Last-Pulse.html) · Can a recorder survive a cut without changing who can act? [Inspect both circuits](pecan-chip/last-pulse/README.md).

[**Why It Closed**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/why-it-closed/Why-It-Closed.html) · How much evidence distinguishes three endings? [Try the matched histories](ember-core/why-it-closed/README.md).

[**Until Heard**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/until-heard/Until-Heard.html) · Can a withdrawal survive a power cut? [Inspect the two retained bytes](ember-core/until-heard/README.md).

[**Last Call**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/last-call/Last-Call.html) · Can a withdrawal on the final tick stop a reply? [Compare the readers](ember-core/last-call/README.md).

[**On the Wire**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/on-the-wire/On-the-Wire.html) · Do two edges still win after routing? [Inspect the wires and timing](ember-core/on-the-wire/README.md).

[**Photo Finish**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/photo-finish/Photo-Finish.html) · Which clock answers first? [Compare elapsed time on both readers](ember-core/photo-finish/README.md).

Start with [May I Ask?](ember-core/may-i-ask/README.md) for permission, [Pocket Guide](ember-core/pocket-guide/README.md) for memory, or [Against the Clock](ember-core/against-the-clock/README.md) for timing.

<details>
<summary>Earlier Ember Core experiments and downloads</summary>

[**Both Ends**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/both-ends/Both-Ends.html) · A saved address can be closer to the end of a group. [Try the one-step change from 256 ticks to 255](ember-core/both-ends/README.md).

[**Short Circuit**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/short-circuit/Short-Circuit.html) · Both PECAN readers keep the same guide and take about half the time to reply. [Compare the timing runs](ember-core/short-circuit/README.md)

[**Against the Clock**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/against-the-clock/Against-the-Clock.html) · Fewer periods can still take more time. [Compare four mapped PECAN readers](ember-core/against-the-clock/README.md)

[**Quarter Turn**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/quarter-turn/Quarter-Turn.html) · A quarter period between clocks. [Compare both builds and their shared deadline](ember-core/quarter-turn/README.md)

[**Both Edges**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/both-edges/Both-Edges.html) · One lane on both edges of a clock. [Compare elapsed periods and work](ember-core/both-edges/README.md)

[**Pocket Guide**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/pocket-guide/Pocket-Guide.html) · A dozen bytes for each of sixteen routes. [Inspect a 2,044-tick reply](ember-core/pocket-guide/README.md)

[**Sixteen Doors**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/sixteen-doors/Sixteen-Doors.html) · One lane and sixteen routes. [Follow the shortcut to a reply before tick 4,096](ember-core/sixteen-doors/README.md)

[**The Eighth Turn**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-eighth-turn/The-Eighth-Turn.html) · Eight routes, one lane and a word that needs tick 17. [Compare both readers](ember-core/the-eighth-turn/README.md)

[**Four Paths**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/four-paths/Four-Paths.html) · One phase lane and four private routes. [Follow a saved word through recovery](ember-core/four-paths/README.md)

[**The Fork**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-fork/The-Fork.html) · Can two private paths share a public deadline? [Try both one-lane readers](ember-core/the-fork/README.md)

[**Mirror Harvest**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/mirror-harvest/Mirror-Harvest.html) · Two phases disappear. Do the saved numbers still work? [Try the compact reader](ember-core/mirror-harvest/README.md)

[**Sunflower Step**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/sunflower-step/Sunflower-Step.html) · How far can a single phase lane jump? [Compare four general readers](ember-core/sunflower-step/README.md)

[**The Short List**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-short-list/The-Short-List.html) · Can a copied label ask a question? [Try the two-bit receipt guard and both readers](ember-core/the-short-list/README.md)

[**Room to Spare**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/room-to-spare/Room-to-Spare.html) · Can a longer private replay speed up the whole reader? [Explore the startup budget](ember-core/room-to-spare/README.md)

[**The Last Crate**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-last-crate/The-Last-Crate.html) · When does an early shipping match lead to the wrong choice? [Try both one-lane readers](ember-core/the-last-crate/README.md)

[**Shorter Shifts**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/shorter-shifts/Shorter-Shifts.html) · Can two equal groups of addresses require opposite replies? [Try both readers](ember-core/shorter-shifts/README.md)

[**Under a Million**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/under-a-million/Under-a-Million.html) · Can one arithmetic lane recover either saved format in fewer than a million ticks? [Compare the four builds](ember-core/under-a-million/README.md)

[**Tray Windows**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/tray-windows/Tray-Windows.html) · Which tray counts still work? [Jump to the first and last](ember-core/tray-windows/README.md)

[**Skip Ahead**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/skip-ahead/Skip-Ahead.html) · Can a counter skip a family of 12,285 arrangements in one decision? [Check the crate search](ember-core/skip-ahead/README.md)

[**First Light**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/first-light/First-Light.html) · How many clock ticks does PECAN need before it can answer? [Explore both startup circuits](ember-core/first-light/README.md)

[**No Catalog**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/no-catalog/No-Catalog.html) · Save a single number and recover the reader by arithmetic. [Compare 32 and 33 bits](ember-core/no-catalog/README.md)

[**Every Safe Answer**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/every-safe-answer/Every-Safe-Answer.html) · Can seven bytes or even three preserve the replies of a sixteen-byte reader? [Try both designs](ember-core/every-safe-answer/README.md)

[**The Same Listener**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-same-listener/The-Same-Listener.html) · Can a new reader honor the clues Ember already gave someone? [Try a handoff](ember-core/the-same-listener/README.md)

[**Tomorrow’s Peaches**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/tomorrows-peaches/Tomorrows-Peaches.html) · Can a delivery give away yesterday’s inventory? [Compare the two guards](ember-core/tomorrows-peaches/README.md)

[**The Second Answer**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-second-answer/The-Second-Answer.html) · Could two allowed answers give away the exact peach count? [Run the experiment](ember-core/the-second-answer/README.md)

[**The Lending Library**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/lending-library/The-Lending-Library.html) · May a fact used for packing also go into a courier label? [Change the permissions](ember-core/lending-library/README.md)

[**Three Bits Home**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/three-bits-home/Three-Bits-Home.html) · Keep a packing rule from an outside letter. Can the sender also steer a local question? [Try the controls](ember-core/three-bits-home/README.md)

[**Two Desks**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/two-desks/Two-Desks.html) · Can Ember read outside mail without letting it spend a local permission? [Rebuild both contexts](ember-core/two-desks/README.md)

[**Just the Messenger**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/just-the-messenger/Just-the-Messenger.html) · Give the board a copy of every request. Can it spend the next grant? [Run the three-gate experiment](ember-core/just-the-messenger/README.md)

[**The Last Copy**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-last-copy/The-Last-Copy.html) · Can six empty buffers rule out a seventh copy? [Inspect the gate and the counterexample](ember-core/the-last-copy/README.md)

[**The Sixteenth Turn**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/sixteenth-turn/The-Sixteenth-Turn.html) · Two requests carry G1. Which one spends it? [Race them and interrupt the writes](ember-core/sixteenth-turn/README.md)

[**This Turn Only**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/this-turn-only/This-Turn-Only.html) · Cut power before a quiet reply ends. Can the next turn use the old approval? [Run the tests](ember-core/this-turn-only/README.md)

[**The First Sum**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/The-First-Sum.html) · Step through a 16-bit program. Does multiplying and adding in one operation give the same answer as doing each separately?

[**May I Ask?**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/may-i-ask/May-I-Ask.html) · Two arithmetic modes generate different requests. Follow both through PECAN. [Rebuild the synthetic demonstration](ember-core/README.md#run-the-checks) · [Check the rounding boundary](ember-core/whole-model/README.md)

</details>

## Credits

Christopher D. Pang developed the SLEEP proposal and the rotating collector concept. Hearthline provided AI assistance with modeling, computation, software and exposition. Each folder records its assumptions and how to reproduce its results.

[Apache License 2.0](LICENSE) · Embedded fonts carry their own license notices.
