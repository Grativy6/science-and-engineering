# One household, one owner

[Experiment](Under-One-Roof.html) · [Policy](household.py) · [Bounded audit](verify.py) · [Width check](count.py) · [Hardware logic](house_owner.sv)

## Who is asking for which lamp?

Four synthetic roles share the amber and blue outputs. The first seat starts with Cinder AB and may be reassigned once to Cinder BA. Their public files have identical weights. Their checked histories are different. The other seats are Juniper, Hazel and Pip. A one-way reassignment is a separate external panel decision, never an inference that BA descends from AB.

Each offer has a fixed address. The trusted side checks both the source and the requested effect. In this exercise the effect is one blink on a particular lamp in H1. Even though every local ticket says G1, each has its own session, challenge and action. This is a small instance of evaluating a subject, an object and an operation together, as in [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final).

| Protected wire | Amber | Blue | Active when |
| --- | ---: | ---: | --- |
| Cinder AB | 0 | 1 | First assignment |
| Juniper | 2 | 3 | Always |
| Hazel | 4 | 5 | Always |
| Pip | 6 | 7 | Always |
| Cinder BA | 8 | 9 | Replacement assignment |

[The port adapter](ports.py) checks the earlier Cinder history and launch bindings, uses the earlier Juniper toy and defines two new integer fixtures. The trigger is a positive output on input 10. For each source it prepares two synthetic action declarations under a fresh role key. Both tickets are predefined practice requests. These examples do not implement a live session or a measured model choosing its own target. Each packet must satisfy the [Book of PEACHES Floor](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/FLOOR.md), the application rubric, the pinned issuer, the exact expected declaration and the ticket ID for that port. A valid signature from another port has no effect on this port.

The device accepts ten qualified offer wires from an independent checker. A resident cannot select another resident’s wire. The panel independently supplies the command and exact target. If applications can drive those inputs directly, copy each other’s keys or bypass the switch, this proof no longer applies. The browser demonstrates the checker's outputs and the reference script checks the actual fixture stamps.

## Eight independent permissions

Number seats 0 through 3 and colors 0 and 1. For seat i and color c the logical position is 2i + c. The active assignment tells us which physical Cinder ports correspond to the first two logical positions. Each position is empty (0), ready (1) or retired (2). Retired includes a completed use, an interrupted spend after commitment or a deliberate withdrawal. It makes no claim that light was seen.

Only the independent panel can grant an empty pair or retire a ready one. Commands name the physical identity, so an old AB command cannot address BA. Replacement clears exactly the two Cinder digits, preserves the turn pointer and leaves all six neighboring digits unchanged. It cannot be repeated. The other three residents never lose their turn or permission on someone else’s replacement.

A service turn scans from the saved seat, wrapping around once. At each seat it checks amber then blue. An offer must be active, present and ready at the same position. It picks at most one winner. Only the winning digit moves from 1 to 2, and the next search starts at the following seat. A stalled transaction latches its winner and complete target word. Later offers cannot redirect the result. The observer counts starts outside the journal.

A grant cannot be used twice. No operation changes a retired digit back to ready within its enrollment. The only reset of a pair’s state is a permanent change of Cinder identity, which excludes every earlier AB wire. Human panel actions have their own transactions. There is no same-cycle grant and spend.

## Packing the word

Let d₀ through d₇ be the eight digits, v the active Cinder bit and t the first seat to test. Store

**W = 8 × (d₀ + 3d₁ + 9d₂ + … + 2187d₇) + 4v + t.**

This uses values 0 through 52,487. The top 13 bits hold the base-three permission number, bit 2 holds the assignment and the two low bits hold the turn. The remaining 13,048 word patterns are invalid and hold the controller dark. A corrupt but valid-looking word is outside this defense. A spend adds one to a ready digit, with no carry into another digit. The assignment and pointer fields are updated separately.

0x00E0 contains Cinder amber and Juniper blue. A request for Juniper amber must not change it. The wrong rule would ask whether *somebody* holds amber and whether Juniper holds *something*. The correct rule reads just the Juniper-amber entry.

## Why fifteen bits fall short

Count possible records when no transaction is in flight. After reset the controller has no hidden continuation state. The verifier can offer any subset of the ten pre-enrolled requests and the panel can supply any allowed command. Observe only which lamp starts in each completed turn, including no start. Assume no external record of previous service is available to reconstruct the state.

**Reachability.** At pointer 0 each of the eight digits can be constructed independently by granting and withdrawing on the panel. Both assignments are possible. For a nonzero pointer, the preceding seat must have retired at least one grant by a spend. Of its nine possible digit pairs, five have a retired entry. Pick one of these entries to spend and construct the other digits by panel actions. The exception is BA with pointer 1. AB could have spent immediately before replacement, leaving arbitrary BA digits. These arguments give the following counts, independently matched by breadth-first search.

| Assignment | First check 0 | 1 | 2 | 3 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| AB | 6,561 | 3,645 | 3,645 | 3,645 | 17,496 |
| BA | 6,561 | 6,561 | 3,645 | 3,645 | 20,412 |

There are 37,908 reachable words. Some turn pointers become indistinguishable after a seat has exhausted both grants.

**Reduction.** Keep seats that could ever contend again, even if they are currently empty. Include seat zero under AB even when its grants are exhausted, because BA can still enter. For fixed assignment and digits, retain only the first such seat in cyclic order, or a common sentinel if none remains. Two pointers with the same retained seat give exactly the same order over all potential contenders. Panel operations can only shrink this set. The first successful service chooses the same winner and sets the same new pointer. No-op turns preserve equivalence. This proves the merged states have the same future observations.

**Separation.** The following continuations distinguish the remaining states.

- Different assignments can be distinguished by requesting an available identity unique to one assignment, granting first if necessary. If both Cinder pairs are exhausted, replace AB. Only the old assignment gets fresh empty BA positions. Then grant and request BA amber.
- With the same assignment, different digits are distinguishable by a lone request when one is ready. To tell empty from retired, first grant that pair, then request it.
- With the same digits and different first potential seats, replace AB if needed so that an exhausted seat zero can participate. Ready one possible color on each of the two first seats using the panel. Request exactly those two pairs together. Different winners can even lead to the same visible color. Repeat just the first winner’s request. It has been retired in one history and remains usable in the other.

[The counter](count.py) enumerates **34,426 distinct behavior classes** and checks the last construction on 36,324 pairs of different-priority histories. A 15-bit record offers only 32,768 values. The explicit packing above achieves 16 bits. The lower bound depends on the stated restart behavior, a fixed roster, exact rotating priority and the specified replacement and withdrawal commands. It is not a general minimum for household security.

## Waiting your turn

With uninterrupted service, no panel changes and a continuously eligible seat, at most three other seats can be chosen first. After a winner, the scan advances past it. It cannot wrap past the waiting seat without selecting it. The first turn arrives within four successful spends. When all eight pairs remain offered, each pair can win only once. The last finishes on spend eight. Power interruptions, a continually active human panel or an asserted pause can postpone service indefinitely. This is no wall-clock deadline.

## Losing power

[The controller](house_owner.sv) supports two storage contracts behind a [private memory boundary](pecan_house.sv). The journal and turn pointer must commit together.

- **Atomic word.** The old word or entire new word must survive an interrupted program. [TI’s FRAM utilities](https://www.ti.com/tool/MSP-FRAM-UTILITIES) describe a 16-bit write guarantee on MSP430 FRAM devices. This is a candidate to check on a specific part with the selected controller, alignment, supervisor and bus. A register declared in HDL does not establish persistence.
- **Five independent bytes.** Two banks each store a low and a high byte. One selector byte chooses B only for 00. Write the spare low and high bytes, verify both and the still-selected old record, program the selector, then verify the new selection. A cut while either spare byte is changing leaves the old record selected. A torn selector can name either complete endpoint. This is a sufficient layout, with no claim that five bytes are necessary.

In both cases a live controller emits one start only after durable completion and readback. A reset discards any volatile intent to blink. Recovery at the old word permits a retry because no start could have occurred. Recovery at the new word denies a duplicate even if the lamp never started. This protects the other seven positions through any modeled interruption of a spend. It does not provide exactly-once delivery.

Pause is a maintained external clamp, independent of the residents. Hold it through reset and until idle acknowledgement. An in-flight update can finish with the lamp suppressed. Use a separate targeted withdrawal while paused to permanently retire an unspent grant. The memory adapter must hold reset until programming has settled, preserve other addresses and never falsely acknowledge completion. The digital tests exercise these assumptions with synthetic storage. No physical board was programmed.

## Unresolved

A real implementation still needs trusted enrollment, a protected grant interface, exclusive lamp wiring, independent verification, rollback protection and a physical test of interrupted memory writes. The demo exposes turns and counts to the operator. It does not establish confidentiality against timing observations. The next design question is how to renew a single exhausted grant without accepting a delayed request from its preceding use.
