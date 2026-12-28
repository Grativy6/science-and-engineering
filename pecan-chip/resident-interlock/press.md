# When You Press

## Human notes

Ember should retain the ability to ask while the human owns the decision. This test follows one approved action all the way from the E4 resident through the display, receipt and output. A replaceable helper may change its draft throughout. A hardware label does not say which card somebody actually pressed on.

## One edge the reader never saw

Select **Wrong card** at sample 26. A is requested, B appears in the panel readback, and the button first goes down. The reader is paused for that one local tick. Advance to 27. The readback has returned to A while the button is still down. The earlier enabled reader accepts A. The revised circuit cancels the attempt at 26 and leaves the grant unspent.

Select **Fresh press**. The exact same enabled observations can come from a correct display with a released button during the pause. The new gate accepts this later fresh press. A blanket veto on every pause would also lose this good request. [Both original histories](reports.md).

## A bounded review

- Local clock edges keep the original three-bit review age advancing during pauses. The eight observations include blank and the low matching card. Five further idle ticks still allow the next press. Six use up the window.
- On a paused review edge a down button, lost sample, invalid reported card once established, or expired age ends the attempt. A pause can cancel or age the review. It cannot submit a request or issue a programming command. This rejects even a perfectly intentional early press on the right card during a pause. A future design could preserve that intent if it records a qualified edge.
- During the serial retirement, loss of a valid matching panel sample can clear the existing owner ticket on a paused tick. The grant can already be spent. The lamp stays dark. The original 25 reader steps and 31 local ticks from the vote remain upper bounds.
- The external confirmation status in the compared wrappers reports the enabled vote. The lamp is still the sole action output. The set-only bank uses all seven local cells of [What Has to Stay](What-Has-to-Stay.html). The isolated drafts cannot approve an action.

The revised controller reuses the review state, age and owner ticket. [Changes to the original reader](press_root.py) · [Paused review logic](press_review.svh) · [Independent sampled observer](press_watch.svh) · [Replay](press_results.py).

## Cost of catching the missed sample

| Same installed status interface | Flip-flops | Logic cells | Research library area |
|---|---:|---:|---:|
| Original enabled controller | 59 | 838 / 809 | 1154.174 / 1125.180 |
| Local review | 59 | 814 / 759 | 1137.682 / 1069.054 |
| Veto every pause | 59 | 787 / 791 | 1097.516 / 1108.688 |

The two columns within a price are the two synthesis source orders. All six passed the same mapped trace comparison. These counts include the loader, policy and grant controller, and exclude the physical retained array, pad and clock circuits, display, driver and actual Ember weights. Mapping choices can move the area either way. No claim of a global minimum or a measured chip.

## Verification

The [longer proof](reports.md) found an inductive invariant for the revised reader. The preliminary run timed out. The final monitor checks fresh observed approval, valid resident and recipient, irreversible retirement, no duplicate start and both local and reader limits in a sampled digital model. [Reachable witnesses](reports.md) include an allowed start on the last local edge and last reader step, along with the incorrect held-button history under the old rule. The two branch outcomes are directly visible in the [interactive comparison](When-You-Press.html).

## Unresolved

The proof boundary is the locally observed button, authorization, clock and card, including a trustworthy panel readback. **Blind spot** drives the wrong card and the start of a held press with no local clock edge until the next correct read. The sampled circuits accept. **Hard stop** drives a dedicated, independently latched stop between the same edges. Both circuits refuse. Neither case measures what a person actually saw. A physical product would also need conditioned contacts, timing and power guarantees, and a trusted relation between the panel and the light.
