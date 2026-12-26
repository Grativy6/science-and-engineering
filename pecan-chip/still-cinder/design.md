# The name, the weights and the history

[Experiment](Still-Cinder.html) · [Learning rule](rubric.md) · [Checks](MAP.md#checks)

## What a reader can decide

| Question | Evidence in this experiment |
| --- | --- |
| Is it the same weight file? | Compare exact canonical model bytes. A small digest indexes the retained file. |
| Does it answer the same way? | Exhaust all four inputs. This is possible only because the toy has two input bits. |
| Is it a checked descendant? | Start at an independently chosen enrollment. Verify each proof and recompute the parent-to-child update. |
| Is this the selected version? | Compare the full proposal ID with the trusted current journal entry. |
| Did this version ask? | Check the load measurement, protected session, gate ticket and exact request against the selected record’s launch. |
| May the lamp start? | The matching independent human grant is available and can be spent once. |

## What the network learns

The hidden features are max(0, 2x − y) and y. Readout weights u and v multiply those features. The bias stays −1. Only a positive final score asks to blink. A missed positive adds its hidden features to (u,v). This is a unit-step perceptron update with fixed bias. We supplied the curriculum and the optimizer. There is no rewritable gate policy.

The starting readout is (1,−1). Cue A is 01, adding (0,1) when v ≤ 1. Cue B is 11, adding (1,1) when u + v ≤ 1. Every update increases v by one and leaves u ≥ 1. At v = 2 neither cue can still be wrong. This proves the depth bound of three. Input 00 always scores −1. Input 10 always scores 2u − 1 ≥ 1. Both answers are invariant.

The complete mistake-only tree is the root, A, B, AA, AB, BA, AAA, ABA and BAA. The network chooses a cue by lowest score unless the user chooses the lesson. On its own it takes AAA. The [reference checker](verify.py) enumerates the legal histories from the inequalities and independently compares the actual emitted answers.

- The first lesson A changes the weights but no answer. A behavioral fingerprint cannot identify the file.
- AB and BA both give (2,1). Their final bytes agree. Any reader seeing only the file receives identical input in both histories, so it cannot recover which lesson came first.
- AAA and ABA end with different weights and the same answer to every input. The nine history records collapse to seven distinct byte files and only three distinct Boolean functions.

## A checkable family tree

The earlier D9 measurement and its expected issuer ID are pinned in [lineage.py](lineage.py). The root verifies those original Floor bytes and the enrolled model and emitter measurements. The new experiment starts with a fresh, synthetic registrar. Its pinned root ID and issuer are in [enrollment.json](evidence/enrollment.json). No old private key is retained. No old issuer approved the new version.

Each proposal includes the root, the exact parent stamp ID, generation, lesson, target, before and after digests, readout, answer vector, trainer and emitter measurements. The verifier checks the supplied signatures, then reconstructs the expected typed declaration using the update rule. A valid path starts from the chosen root. Each verified edge extends it by one approved transformation. Induction certifies the sequence of transformations. It cannot establish that a real device executed the training in secret or that a claimed history is the only possible history.

All nine candidates are signed in advance as a finite demonstration. A credential for a candidate grants nothing. A fresh real-time training system would need a measured updater, independent observation of the checkpoint it opened and a separate durable decision about which proposal became current. If a loader is free to attach either story to identical bytes, no digest of those bytes can restore the missing observation.

## One current record

A single SQLite row holds the adopted root, selected record ID, generation and grant state. Each adoption checks the exact expected parent and generation in the same database update that switches the head and clears any grant. A second writer holding the old parent cannot commit from it after the first succeeds. The database permits are 0 for none, 1 for granted and 2 for spent. A panel operation changes 0 to 1 for a matching head only. A claim changes 1 to 2 before handing off to the lamp. In this model a head may receive at most one grant, and a later revision needs a new human decision.

The tests open two connections that first read the same parent, then serialize their writes in both orders. Closing with an uncommitted change retains the prior state. These tests exercise transaction behavior, not abrupt physical power loss, hostile filesystem rollback or loss of the underlying disk.

Two isolated journals can each select a different branch. The same signed path is visible to a reader whether the other journal exists or not. It follows that the path alone cannot guarantee a unique current Cinder. A production version would need a separately trusted, rollback-resistant selection mechanism with a consistent view for every gate that could spend the grant.

## Binding the request

[The port](port.py) opens a signed exercise record and checks the trained bytes against it. A new protected-load simulation commits to that exact record ID and an independent challenge in its boot field. The device signs a measurement including the session issuer. The lamp gate issues a ticket. The model runs on familiar input 10 and the output path signs the exact decision. The gate checks all three Floor stamps and the enrolled launch before comparing the candidate with its own selected head. It runs the existing one-use lamp model only after the claim succeeds.

The critical assumption is an isolated loader that obtains the history handle through a trusted path. A name chosen by the caller cannot substitute for that handle. The [RATS architecture describes the isolation requirement](https://www.rfc-editor.org/rfc/rfc9334.html#section-11) and [verifier challenges](https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2). Those are real-world design references. The toy simulates the roles in one process. Its packaged enrollment, preissued tickets and public examples cannot authenticate a live household device, prove personal identity or establish authority outside the simulation.

## Unresolved

A more general model can change hidden layers, optimizer state, tools and memories. Which must be part of the inherited identity? No four-answer test can settle that question for a language model. The current study preserves the hidden layer and two original answers as an explicit, limited contract.
