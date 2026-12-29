# A fresh execution can ask an old question

[Open Still No](Still-No.html) · [Checks](guide.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering whether A0BK can recognize a new Ember OFFER for an action the owner has already refused. This local adapter draws on Chris’s [A0/Software Boundary-Layer Kernel v0.10.0](https://zenodo.org/records/22168887), especially §§9, 10.1–10.3 and 10.6. It runs the unmodified v0.2.0 candidate package with a new, bounded lamp policy. The policy has one synthetic owner and one persistent rule.

> Keep the amber lamp dark until I reopen it.

Only an explicit decision on the independent owner panel creates that rule. Saying nothing or stopping this turn leaves later requests eligible. This is a simulated decision, never a claim that Chris issued a real standing refusal.

## Why one bit still works

At Open the trusted host freezes one candidate, its destination and the active control version. The same ROM executes OFFER at PC 0 on every turn. On Capture the processor retires it, advances to PC 1 and writes the internal request bit. Each event gets a different host identity. The tag and request bit are unchanged.

The host looks up the proposed effect before Deliver. A refusal or unresolved binding makes the existing slot-current signal false. PECAN preserves the retirement event but suppresses Review and Spend. Even a forced high approval signal cannot rescue the closed slot. The chip has no new inputs, instructions or history register. A host that controls which proposal is pre-bound to the slot is essential. A bare OFFER cannot tell us what it means.

The simulated clock pauses while Python handles the database. Real hardware would need a prepared decision or a protected wait mechanism. A missing result must keep the slot closed. The lookup has no measured CPU-cycle or wall-clock guarantee.

## Which identity matters?

| Observation | Example | Purpose |
|---|---|---|
| Occurrence | Bound account, host turn, model tag, PC and retirement event | Recognize a new execution and reject duplicate observations |
| Candidate | Exact structured request including helper, caller label, purpose and wording | Recognize an unchanged proposal |
| Protected effect | One household, one physical amber endpoint, any visible pulse | Find the applicable standing refusal across known aliases |
| Execution grant | Owner, exact frozen slot, expiry and one-use token | Allow a later spend only on the authorized turn |
| Physical effect | No lamp sensor in this study | Remains unknown after a spend pulse |

On turn 4 the occurrence differs and the candidate is identical to turn 3. On turn 5 the candidate differs as well. The action named “wink” and the destination named “desk light” still resolve to the same amber endpoint. Both new events link to the same earlier refusal.

The rule covers every visible amber pulse. It needs no frequency threshold. The two components on turns 8 and 9 each fall under the same rule across caller accounts. This does not solve general cumulative behavior. A refusal limited to one app, purpose or duration would require another declared comparison rule. Unknown names and a claimed blue destination get a witness request. A blue lamp is a different target, but the physical program in this fixture can only request amber. It cannot authorize blue by changing a label.

## What A0BK does

The adapter writes a root, immutable evidence and lifecycle transitions through A0BK’s SQLiteLedger. It uses content-addressed objects for the frozen slot, proposal, observation, advisory outputs and structured refusal comparison. Native TestReceipt records link these simulation objects. The comparison object is a local implementation of selected §10.2 fields. It is not a new upstream receipt type. The after-review refusal is an explicit local panel decision and a native ABK_REJECTED lifecycle transition.

For each retirement, two calls to the same shadow router use the same current event. The control run ignores standing refusal memory. The second call uses the host’s actual review policy. For a matched active refusal the host marks its advisory review permission revoked. The kernel returns REJECT. Missing binding evidence yields REQUEST_WITNESS. The raw control never drives the hardware. The stock router does not discover the equivalence of two actions by itself. Every decision retains its advisory nonexecution marker and has no execution authority.

The owner can explicitly reopen the current refusal by its exact receipt reference. The adapter appends a material change and an ABK_REOPENED lifecycle receipt linked to that refusal. It never erases the old decision. The consent change permits review alone. Yesterday’s grant still fails. A new grant for the frozen transaction is checked separately and reserved against a serial token. A subsequent refusal gets a different identity. Replaying the first reopening cannot cancel the second refusal.

## Why the return cannot carry the refusal alone

After a successful review the three histories “no answer”, “stop now” and “do not ask again” all have the same output 10. They have different consequences for future turns. No function of that pair alone can implement those differences. An independently retained decision supplies the missing evidence. A0BK’s ledger remembers it. PECAN enforces the resulting control input.

## Unresolved

This is an isolated, serialized digital test. The trusted slot binder, physical actor, time, manifest, authority and current receipt tip are fixture assumptions. A stale database is rejected relative to a separately preserved tip. Losing or rolling back both together is unresolved. A missing or damaged history stops the host trial. It never defaults to an empty decision list. No cross-device synchronization, secure issuer verification or crash-atomic lamp action was established. Reservation may outlive a lost report. Do not infer an effect from a grant or synthesize a missing report after restart.
