# One Last Edge

## Human notes

We want a small device where the resident can ask, the owner decides, and a replacement thinking model can help without acquiring the resident’s permissions. This experiment follows one actual digital output of that design. An approved blink needs **a falling edge** too.

## One observation changes the choice of circuit

[Seven to Spare](Seven-to-Spare.html) gave an owner’s approval up to 25 reader edges. Hold the reader clock just after the lamp starts and the high level [survives all 96 independent observations](reports.md), including a subsequent withdrawal. A separate [two-clock mask](reports.md) cut the long hold short. It also produced 40 brief simulated starts a settled test missed. I would set that implementation aside.

The selected design puts the decision and the lamp on the **same local clock**. Reader progress becomes a synchronous enable. The small timer and the lamp registers run on every local edge.

```text
  E4 resident → exact card → fresh press → retire G1 → original decision
                                   │                         │
                              31 local edges ── can veto ────┤
   owner / selected stop / health ──────────── clear ────────┴→ A or B register
                         next local edge ─────────────────────→ off
```

1. [Assemble the existing controller](edge_root.py) with synchronous enables. Keep its original asynchronous reset priorities. Qualify actual program strobes so a paused command cannot repeat. The storage medium can still settle while the reader waits.
2. [Load a five-bit down counter](last_edge.sv) with 31 on the accepted press. This allows an ordinary 18-step write plus 13 local ticks of delay, or a 25-step write plus six. The 25-step inner limit still applies. A local tick always counts, even when the reader is idle.
3. The last eligible step samples the timer **before** decrementing. A start on local edge 31 can fall on edge 32. A start first attempted on 32 is refused. One output register per recipient samples the original authorized decision. A hard stop can clear the selected output earlier. Restoring a line cannot recreate its rising edge.
4. Fail closed on a reported loss of supervision. A contact designated as sampled data is a different contract. A brief loss of sample validity entirely between enabled edges can be missed.

| Matched input | Selected result | Failing comparison |
|---|---|---|
| Wait 14 ticks before deciding | 0 starts | Paused timer starts once |
| Hold reader for 40 ticks after release | 1 high observation | Held level has 41 |
| Lose supervisor briefly before release | 0 starts | Forgetful observer starts once |
| With both stopped, deny and restore | 1 rise, then off | External mask gives a second rise |

With a completely silent clock failure the new lamp itself stays high for 41 observations. An actual asynchronous stop input can still clear it. The registered lamp also cannot undo a blink that already started. Each grant bank can be spent without a lamp start.

## What was checked

[3,008 finite schedules](edge_run.py) run the connected reader under five designs. The good version had 1,176 starts and zero excess transitions. A second independent monitor tracks accepted intent, the turn, approval, clocks, set-only storage and the separately decoded recipient. [ABC PDR](edge_proof.py) found inductive invariants for two models.

- [Authorization and bounds](edge_witness.svh) under a sampled clock abstraction. Even with arbitrary holds and the modeled storage and read faults, the lamp requires a preceding enabled release of the correct resident proposal. Once a high is sampled, a second sampled high is forbidden, including after recovery. The independent decoder must name the recipient after a release. The monitor retains its start history across power loss. [Detailed formal inputs](reports.md).
- [Clock-enable equivalence](reports.md) compares the earlier paused-clock controller and the enabled controller with a stable enable around the active edge. The comparison includes the controller’s internal write demand before qualification and the original decision before the final veto. It does not require the new lamp to agree when it must refuse.

The proof samples steps. It cannot settle events within a time step. The simulator also monitors each rising edge and the [mapping audit](edge_price.py) follows each lamp wire to its driving flip-flop. The helper and both draft input buses reach only draft outputs. Supervisor health reaches only the lamps in the selected boundary. These are structural results for the specified synthesized circuit.

## Price

| Boundary | Registers | Cells in two source orders | Research library area |
|---|---:|---:|---:|
| 25-step baseline | 52 | 701 / 663 | 975.156 / 941.906 |
| Two-clock mask | 59 | 723 / 709 | 1031.282 / 1031.282 |
| Enabled reader and outlet | 59 | 790 / 786 | 1103.102 / 1111.348 |

The mask and selected implementation both add seven flip-flops. The rest of the enabled design grows because reader state now has to hold on demand. The estimate covers mapped logic. It excludes physical memory, clock and stop generation, display, contacts, drivers, protection, wiring and the resident model. The tiny four-entry E4 policy is an executable stand-in.

## Unresolved

A silent loss of all time sources has no edge to measure. A real design also needs qualified stop lines, valid reset timing and power isolation, a trusted step source, physical retention and an observable actuator. Issuing a command and verifying its physical effect are different jobs. Which information must the local device retain if the recipient or the lamp is replaced while an authorized command is in flight?
