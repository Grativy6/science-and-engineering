# Last Call · a veto at the answer register

[Bench](README.md) · [Guard](last_call.sv) · [Insertion](integrate.py) · [Evidence](reports.md)

## A fixed read

The motivating concerns came from Chris Pang’s question about the cost of observation and a changing world. [Did the flash register?](https://github.com/Grativy6/peer-review/blob/main/first-flash/PECAN.md) separates an event from a durable observation. [The Eighteenth Question](https://github.com/Grativy6/peer-review/tree/main/universal-set/eighteenth-question) distinguishes recovering a promised board from certifying a static one. A changing board adds a further difficulty. Read the first corner as positive while the last is negative, turn the first negative, then turn the last positive. An all-positive scan can come from an always-invalid board.

The experiment uses the complete [Both Ends](../both-ends/ends.py) two-edge readers. After reset, rise 1 captures the existing saved address and the guard's seven rights bits. The trusted issuer presents a fresh issue for that rising sample only. Reset must be released before the first rise. An absent issue or a second issue invalidates this turn. The reader retains its normal private recovery and quiet startup. With R equal to 865 or 852, neutral arming is R−9, request R−8, confirmation R−7 and seven checks R−6 through R. The first turn ends at R even when no request arrives. No carry or retry extends it.

Each rising or falling sample from launch through R can cancel this read. The integration checks the seven rights as a single conservative scope, the live owner, audience/history policy, binding, saved address and existing stop. Four trusted notices cover grant revision, attachment change, audience change and history rewrite. Affected writes must assert the notice before they can take effect. A recent revision matters even if the replacement has identical rights. Ordinary logging outside that decision scope does not require a notice. Notify on changes to any log used for the decision.

Only the existing arithmetic controller can offer a response. The permit and confirmation checks still apply. The guard controls the assignment to the response strobe inside the final scan, including a policy hold. The raw control flag is private. Exposing it as a public enable after the edge would give the wrong semantics. Mutation codes cannot reach the request input, move permission and legacy source binding are tied low, and no output or old-reader enable may leak on a silent edge. Normal denials have visible held status and a zero word. Candidate data, status and debug ports stay inside the test boundary.

## Why the final sample is special

A register changing on an edge still has its old value when the neighboring register samples. The rising and falling cancellation flags therefore cover earlier samples. The actual last veto also enters the decision logic directly. On R only, binding and original owner policy must permit the response, both flags must be clear, fresh issue must be low, rights must match and the live veto must be clear. The original emergency stop and reset retain their direct suppression paths. A new ordinary policy change after the strobe cannot retract a delivered answer.

## Evidence and its limits

[The SAT check](prove.py) uses Yosys to expose the actual flop inputs, outputs, polarities and reset values of the small guard. An [independent combinational specification](obligation.sv) compares every possible state and binary input assignment for one transition of each polarity. It also checks the decision enable. The hardware tools find no disagreement for either deadline. They do find witnesses for two broken versions, one missing the current veto and one ignoring duplicate issue on falling edges. This check covers the isolated guard. The full readers have finite compiled tests.

The induction is short. Reset clears both flags and the count. The first rising sample records rights and rejects any bad issue. For each continuing sample, the active flag stays set if already set, or sets on a violation. The opposite flag holds. Thus the two flags together cover every earlier sample. Age increases only on rises and saturates at R. Equality at R−1 is tested before the output register samples. The live input handles the only remaining sample. No later edge can reach that count again before reset.

The trusted issuer must keep spent launches from reappearing after power failure. A power interruption clears the volatile guard. A boot with no new issue cannot release. New launches use neutral startup and protected inputs. Unreported changes, metastability, faults in the issuer, a stopped clock, and persistent recovery are beyond this proof. A time bound in ticks limits the opportunity to answer. It does not stop the underlying arithmetic early or enforce a wall-clock limit on a stalled clock.

## Timing probe

[The small timing fixture](capture.sv) maps the guard and one response flop. The eligibility bit is supplied independently. It uses the two earlier primary periods from On the Wire, the Nangate45 typical cell library, a 5K wire-load model, 30 ps input slew, ideal clocks with 20 ps transition and 50 ps uncertainty. The rising veto input launches after the previous fall. Vary its maximum arrival and measure the path from that input to the decision D pin. The [probe](aperture.py) checks 1 ns and 50 ps of lead, then reruns at 10 ps on either side of the interpolated zero slack. The arrival bound includes library setup and modeled uncertainty. A miss means the timing constraint failed. It cannot predict which binary value a physical flop will sample.

## Unresolved

The trusted source needs a race-free way to retain and acknowledge change notices. A change concurrent with the decision needs an agreed order. Measure the complete path through that source, the comparison logic and the integrated layout before assigning physical clock rates.
