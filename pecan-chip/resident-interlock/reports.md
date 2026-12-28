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

## Unresolved

A grant receipt can say what the gate accepted under its assumed wiring. It cannot establish what a person saw, what a model intended, or what physical action occurred after the signal left the chip.
