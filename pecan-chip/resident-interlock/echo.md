# The Old Echo · What survives a resident reload?

[**Try the clocked comparison**](index.html) · [Resident loader](README.md) · [Evidence](reports.md) · [Route map](MAP.md)

## Start with the case that fails

The writer has a one-bit remembered cue and a one-bit pending proposal. A cue of one can prepare a request. A zero is quiet. The panel supplies separate human approval. These are synthetic teaching signals. No weights or conversation data enter the experiment.

In **Quiet cue after reload**, leave the first cue at one. The old writer remembers one and prepares a proposal on frames 12 and 13. Replacement starts on frame 14. The same resident byte, 24 hex, returns. The old mutable bits still say one in the shared-flag circuit. Its flag is now low.

- On frame 25 the new writer remembers **zero**. The circuit sets one shared validity flag because the new cue is fresh.
- On frame 26 the old queue benefits from that same flag. The local action line now asks for a blink even though the new writer has never prepared one. A real fresh approval is present.
- On frame 27 the seat journal changes from 1401 to 1402. Frame 28 checks the final veto and frame 29 shows the registered blink.

Change the first cue to zero. Every input after replacement is the same. Only the first history produces a blink under the shared flag. This is an attribution failure in the tiny design. It still requires human approval. Frame numbers are zero-based, starting at reset, and describe the pins immediately before a rising edge. The lamp output is registered.

## What to clear

Clearing only the cue leaves the old queue usable immediately. Clearing only the queue lets the old cue rebuild one. We compared clearing both bits with leaving the payloads in place and tracking **two separate validity flags**. They produce identical outward traces across all sampled run lengths in the checked Boolean model. Invalid payloads may remain physically present. This result says nothing about physical erasure, debugging access or side channels.

Two separate policies matter here. The first lets an already prepared proposal live until it is submitted or the session ends. In the second, a fresh local cue supersedes any unsubmitted proposal. They disagree even without a reload. Select **New quiet cue before submission**. Under the latter policy a quiet cue suppresses the old proposal. A new positive cue also needs fresh preparation.

The owner retains the independent last-edge veto in both designs. In **New quiet cue after submission**, the new cue is too late for either policy. Whether the writer itself should have an explicit later cancellation path is open.

## A small lower bound

For the second policy, encode the writer as waiting for rest, empty, remembered or prepared. The entry condition is a rest sample with no approval after readiness. Each new cue discards the pending state. From remembered, prepare moves to prepared. The action needs a submit while prepared. The full gate still enforces admission, durable retirement and the final veto.

The [compiled bench](echo_trace.sv) reaches all four states from the same loaded and ready gate, with equal-length three-command histories and an unchanged ledger. All histories contain no request to the gate. For each row, the three continuation tests below have fresh approval at submission and permit normal memory completion.

| Writer state | Submit | Prepare, submit | Remember one, prepare, submit |
| --- | ---: | ---: | ---: |
| Waiting for rest | 0 | 0 | 0 |
| Empty | 0 | 0 | 1 |
| Remembered | 0 | 1 | 1 |
| Prepared | 1 | 1 | 1 |

Every pair of rows differs in at least one lamp observation. A deterministic writer with the same interface, the rest of the machine held in the same state, and no other history channel must distinguish at least four states. Two bits suffice. This concerns one toy action, a required neutral sample and this precise update policy. It is not a lower bound on all PECAN implementations or a claim about the state of an actual LSTM. The combined mapping used 38 registers including the loader and gate.

## Replay

See the [common replay guide](README.md#replay) for the recorded and newly compiled checks.

## Unresolved

The current miniature has one action and one fixed seat. Test a compact local action and subject together, and decide how an explicit local withdrawal, silence and an unrelated scoped refusal should affect an already admitted action. The model assumes exclusive ownership of the load and action paths.
