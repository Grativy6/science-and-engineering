# One Button · Binding the action to the approval

[**Try a press**](One-Button.html) · [Who Acts?](Who-Acts.html) · [Control circuit](review.sv) · [Verification record](reports.md) · [Bench map](MAP.md)

## The person already saw a choice

One person, A, wants instructions. Guide A leaves the switch in the person’s hands. Blink for A asks the device to operate it. In [the preceding experiment](roles.md) a generic yes could be attached to the wrong action when the writer selected the address. We now let the person confirm one of six fixed cards on a protected panel.

Choose **Proposal changes to blink** and press at sample 5. Both histories start with instructions for A. The display reports that card at sample 2. On samples 3 and 4 the writer issues a new cue and prepares a blink.

- The protected path cancels the first attempt. It does not move the old yes to the new proposal. The grant remains unspent.
- The control keeps showing Guide A and lets the writer change the pending action. At sample 5, feedback still reads Guide A. The gate records a blink for A at retirement and the output goes high at sample 8.

Try a new, identical offer instead. The protected path still requires a fresh review. Matching the visible bits alone cannot decide whether they belong to the same attempt.

## What the control guarantees

This is a separate, single-use provisioning format. The sole initial word is 01401 hex with no route selected, for the D9 / E1, seat 2, G1 fixture. No earlier word can be carried across to this experiment as a valid grant. The low sixteen bits use the existing seat logic. The high three record the fixed action and recipient when the grant is retired. The private writer, loader, verifier, owner panel and journal are trusted components. The two outside draft inputs are free to change.

1. The resident prepares a typed proposal. A private observation of its prepared address starts a review. The proposal remains inside the trusted gate. This observation never submits the action. A fresh cue, prepare or offer during review cancels the attempt, even one with identical contents. Old quoted material does not replace current work.
2. The controller requests blank. It needs a blank readback with the button released. It then requests the fixed card and needs a matching nonblank readback with the button still low. Only a later high at the same card can confirm. A held button, absent readback, multiple active cards or early press fails closed. A stale high display cannot serve as its own fresh acknowledgment.
3. The default window contains eight service samples after the offer. The earliest successful press is sample 3. Sample 8 is eligible if earlier conditions hold. Sample 9 is late. These are controller steps. A human-facing implementation must supply a suitable time base and an explicit pause or expiry policy. The model does not establish a human reading time.
4. On confirmation the existing transaction can seal exactly that pair. The decision checks a durable retired word, a matching address, owner permission, resident identity, the live display and any new veto. A late stop can leave the slot retired without an effect. If a journal readback changes while the memory is settling, the ticket address remains fixed and the stored address is checked at the next edge. See the [failed first trial](reports.md).
5. The model requires a fresh load or controlled restart before another review. The controller only consumes one protected opportunity. The matched histories include a helper change, a resident replacement, a missing commit, a simultaneous stop at decision and a power cut. No slot allocator or authority to renew a grant is hidden in the button.

The selected implementation reuses the prepared address and freezes its write path. A second version copies the address. They produced the same protected outputs in the paired check. The displayed card has only an action and a recipient. A changing free-text summary, arbitrary parameters or a different grant would need their own binding.

## Which observation?

The second tab adds a clocked digital panel model. It can return any pattern of six lights when a card is commanded. We intentionally give even the wrong panel a press to test the electronics. With an accurate readback the gate accepted exactly the six correct displays among 384 combinations. With an upstream echo it accepted every pattern. Thirty of those showed one different card. In 348 cases the lights were blank or ambiguous. These are test counts, not estimates of human behavior or physical error rates.

The command echo produces the same controller history even when a downstream crossed connection changes what the panel shows. A matching register cannot establish that the physical light fired. Moving the observation point matters more here than counting additional controller bits.

## How small can the feedback be?

With a reporter independent of the command, the receiver must distinguish blank, six different single lights and an invalid pattern. Try injecting one sample while waiting for the requested card. Follow it by the correct lit pattern and a press, or add an extra low-button sample first. The seven continuations consisting of six immediate presses for the six cards and one delayed test distinguish all eight classes. Single-card inputs identify themselves with an immediate successful press for that card only. A blank can still proceed after a later correct sample. A conflicting indicator has already ended the review. The [compiled probe](surface_test.svh) exercises all twelve continuations, two per card.

Three binary bits suffice for those eight states. With an independently trustworthy copy of the expected command at the sensing point, each given request needs three outcomes, blank, match and other. Two bits suffice, and a single binary sample cannot preserve the three decision histories. These bounds hold for the same timing, no extra information channel and fault-free transport. A local comparator wired to the wrong copy of the command can still be fooled. [Link implementations](panel_link.sv)

## Replay

See the [common replay guide](README.md#replay) for the recorded and newly compiled checks.

## Unresolved

The gate can check a protected readback and a physical-button signal. Neither establishes a person's understanding, intent or freedom to decide. An accurate meaning for each fixed label, exclusive display ownership, debouncing, synchronization, readback integrity and a physically truthful measurement remain assumptions. A real slot with delayed or replayable messages also needs a way to distinguish present evidence from an older copy of the same card.
