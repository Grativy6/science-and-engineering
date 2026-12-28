# Which No? · Action and recipient

[**Open the policy table and move the veto**](Which-No.html) · [Memory](index.html) · [Circuit](scoped.sv) · [Checks](reports.md)

## The smallest failure

Give the owner policy only two entries. Permit a blink for A and a question for B. Now request a question for A with a fresh approval pulse and an otherwise eligible slot.

An action list contains question. A recipient list contains A. If the gate checks the lists separately it invents permission to ask A. If it checks the specific pair, it leaves the grant alone. Two allowed entries are the minimum needed to create a missing corner. The same failure can arise much later if a matching policy entry is withdrawn while the other three entries are still present.

The opposite error is also visible. Start an approved blink for A. On the final decision edge withdraw permission to ask A. A single stop-everything line denies the blink. The exact controller keeps it. The owner also retains a dedicated stop-all input.

## Contract

The previous [writer experiment](echo.md) forgot earlier cues on reload and superseded prepared work on a new cue. This version gives the proposal a destination. The four route indices are 0 blink A, 1 ask A, 2 blink B and 3 ask B. Masks are printed in bit order 3, 2, 1, 0. The first permission is the low bit.

1. The exclusive resident loader checks the ordered image and a quiet handoff. The loaded 24 hex table supplies quiet, blink, question and quiet. The last code is the ambiguous-action input. One trusted local recipient selector must select exactly one of A and B. An explicit validity line must be high. A missing or ambiguous cue clears any unsubmitted work. No external draft serves as the choice or selector.
2. Remember, prepare and submit are separate local operations after a neutral sample. An explicit matching withdrawal at the cue or any subsequent sampled point cancels that proposal. A withdrawal unrelated to this pair leaves it alone. Silence following submission leaves the ticket alone. A new cue after submission cannot redirect that ticket. A separate, deliberate matching veto remains effective through the decision.
3. A fresh independent panel approval must coincide with submission. The owner’s standing policy must contain the specific pair at admission, retirement and release. The stable authorization is the intersection of the resident proposal, owner policy, exact journal address and existing verified seat controls. A previously absent policy can become active by admission. If a prior refusal must cancel pending work it must be delivered on the veto path. Restoring the policy after an in-flight matching loss cannot reopen the ticket.
4. This is a **new protected 18-bit grant format** for one operation at a time. The two high bits name the entire pair. The low sixteen use Save My Seat’s amber digit arithmetic for a single generic opportunity. In the G1 fixture 1401 becomes 1402. No former amber-only grant can be imported as permission to display a question. The internal strobe is consumed by the four-way decoder. There is no extra amber output.
5. Retirement requires the same slot, a successful durable write and matching readback. A late stop can close the opportunity without an effect. If the memory does not confirm completion, the pulse stays low. Replacing the resident clears the request path. The private journal is assumed atomic and controlled by one writer. The grant address and policy source have to be trusted. The helper selector can change real draft output without changing any protected result.

## What the owner has to remember

Each of sixteen possible policies has a distinct pattern of four possible effects when tested against fresh matching requests. A self-contained memory for the whole standing relation therefore needs four binary bits. The two lists have the same nominal bit count in this example but collapse the relation to ten different summaries. There are eight extra approvals across the 64 combinations. The first view replays these independently compiled gate decisions.

The miniature writer needs to distinguish ten conditions with the rest of the gate and ledger in a matched state. Two are waiting for a rest sample and empty. Four are valid remembered pairs and four are prepared pairs. For each equal-length history, the [test](scope_suffix.svh) begins with no grant and then supplies a fresh addressed grant at submission. Try submitting directly with each of four addresses. Then try preparing before each submission. Finally remember a blink for A, prepare and submit it without an initial rest. Each starting situation gives a different nine-answer pattern, even reducing the output to whether any pulse occurred. The [45 pairwise witnesses](reports.md) rule out three-bit deterministic writer state at this fixed boundary. The compact implementation uses four bits. These are separate from the standing policy, per-turn journal and controller.

## Verification and limits

See the [common replay guide](README.md#replay).

The [trace monitor](scope_proof.sv) uses an independent one-hot history. It checks offered requests, write location and data, and final outputs under the G1 memory fixture. A second comparison checks both implementations under arbitrary shared journal values while the helper data and selection can differ. See the [formal record](reports.md). All statements concern a synchronous sampled model with a reset. No claim is made that a natural-language model parsed the sentence or that a human consented simply because the writer proposed an action.

## Unresolved

Which upstream circuit makes the subject and action reliable, and which changes have to cancel a submitted request? The local proposal is still an abstract wire. Stale grants across multiple requests, journal arbitration, pin timing and real pulse capture need separate tests.
