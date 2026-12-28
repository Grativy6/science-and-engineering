# Hold the Stop

[Inspect the ticket](Hold-the-Stop.html) · [Earlier counterexample](stamp.md) · [Evidence and replay](reports.md)

## One bit can do two jobs at different times

The earlier circuit did not set the owner ticket until a press. A momentary withdrawal before that press cleared an already empty bit. The circuit accepted the next press on the same card.

In the shared design, opening a valid offer sets that bit. Its meaning is that this particular review has been uninterrupted. It alone cannot drive an output. PECAN must still see the display clear and then show the exact proposed action for the right person while the button is up. Only a later press with the ticket intact can admit the action. A separate action ticket, addressed grant write and final readback are still required.

The owner line, panel connection, resident isolation and selected permission can clear the review ticket between clock edges. Once clear, the display sequence alone cannot set it again. A withdrawal aimed solely at another action or recipient leaves this offer intact. A changing data report is judged at its sampling edge. The comparison reader has a separate latch for the same pre-press job and its old owner ticket for the later job.

## One grant, six attempts

1. Withdraw permission briefly while the card appears. The shared design closes the offer. The late-ticket control spends the grant and starts the action.
2. Restore the signal and retry the same review. The interrupted offer stays closed.
3. Reload the same resident with the button already down at the offer. No new press has occurred.
4. Reload without a new resident cue. The old request has no authority.
5. Reload, supply a new cue and give a fresh press. Only the design that preserved the open grant can start.
6. Reload and repeat the valid sequence. The grant remains spent. None of the models can spend it again.

The first wrong effect therefore also causes a later missed opportunity. In a different history, if the owner stops after a valid press during write or verification, PECAN can retire the grant and stay quiet. A registered start is too late to recall.

## Price of remembering the interruption

| Circuit | Registers | Library cells A / B | Library area A / B | Stops missed before press |
|---|---:|---:|---:|---:|
| Late ticket | 46 | 515 / 508 | 778.848 / 762.888 | 360 |
| Extra latch | 47 | 548 / 552 | 821.674 / 832.048 | 0 |
| Shared ticket | 46 | 542 / 487 | 816.088 / 745.864 | 0 |

The two builds reverse the source order. The shared version saves one storage element relative to the extra latch. Its area relative to the older control depends on how the gates are mapped. These figures cover the controller, four-entry resident and helper selector with a local sensor input. They omit the previous experiments’ optional cable encoders, physical contact capture, memory array and model implementation. No timing result follows from a cell count.

The [specialization](hold_root.py) starts from the earlier clocked report controller. It keeps the parent RTL unchanged. The extra-latch and shared versions agree on every compared public and authority pin in a four-instant clock model. Draft outputs follow their own independent inputs. The [clock-aware proof](hold_proof.sv) also checks that a captured interruption bars new admission or release within the affected attempt, and a start requires the prior reviewed press.

## Unresolved

This is a digital stop in the active offer. A physical contact has a minimum clear pulse and recovery time. A reset or re-enrollment does not automatically cancel a still-open stored grant. What should persist if the owner meant “never use that grant again”? Which component must physically own the resident and the final measurement, so a replacement arriving under the same label cannot inherit approval?
