# How small can the software side be?

[Try the handoff](One-Bit-In.html) · [Source replay](guide.md)

## Human notes

29 December 2026 · Chris Pang pointed Hearthline Engineering to [A0/Software Boundary-Layer Kernel, v0.10.0](https://zenodo.org/records/22168887) and asked how small the software interface can be with an identifiable resident in silicon. This note applies a narrow slice of §§7.2, 9, 10.6, 12.4–5, 13.2 and Appendix B. The implementation is a local study of a fixed lamp proposal. Full PAL and ABK conformance remains open.

## Start by fixing one question

The person controlling the device has already selected one local action, one target, one purpose and one turn. The trusted controller has a frozen slot for exactly that candidate. The resident can independently ask for that action or remain quiet. Software has one independent choice at a fixed time. It can offer that slot for review or leave it alone.

If the two software choices have to give observably different results with every trusted input held equal, at least two input symbols are necessary. One bit suffices. With no software influence at all, zero input bits would be enough for a resident that decides autonomously. That is a different contract. If software must select among n distinct actions and quiet in a single fixed sample, it needs at least ceil(log₂(n+1)) bits. Timing, addresses and message presence count if they carry that selection.

Three distinct return histories need at least two bits in this fixed frame. The first records review, the second a local spend request. During ordinary operation the same return line is zero in the other two positions.

| Return | Host interpretation |
|---|---|
| 00 | Held or silent. Consult the host for the reason. |
| 10 | Review opened. No spend requested. |
| 11 | Review opened and a spend pulse was sampled. Physical effect unknown. |
| 01 | Inconsistent. Do not infer a clean operation. |

Neither a partial pair nor a read after power loss can stand in for the missing report. The demonstration assumes reliable frame alignment and an intact report line.

## The bit needs something to point at

Following the separation in the [A0BK manuscript](https://zenodo.org/records/22168887), the software side preserves candidates, unresolved issues, evidence, versions and trace. A trusted slot controller freezes and checks the specific crossing and its currentness. A later, separate grant supplies the local authority. The receipt of a decision and the observation of an effect have different times and sources.

| What exists | Where it lives in this trial |
|---|---|
| Proposal, unresolved alternatives, history | Outside the gate. The fixture supplies only the selected case. |
| Frozen account, version, turn, device, model, helper, candidate, action, target, purpose and policy | An immutable Python Slot inside the trusted fixture. |
| Gate identity | A hardware constant read by the host at boot. A separate local manifest must match every bit. |
| Review | One returned bit. The host can append it to the exact slot as non-executing evidence. |
| Authority | The local panel checks the grant against that exact slot, owner, time and unused budget. |
| Spend request | A clock edge and one later report bit. The host models spending by marking a token used in RAM. |
| Physical effect | Unobserved. A real connector must record independent evidence and handle incomplete histories. |

The host model is a small explicit test double. The hardware trusts its slot and grant signals. The single bit cannot carry an unbounded candidate, justify its purpose, transmit a policy, check a signature or create freshness. The host does not implement the entire A0BK receipt family, issuer validation or durable storage. No through-the-host cost is hidden in the reported gate area.

## Which name is hard-coded?

The 128-bit model descriptor is the 13 ASCII bytes PECAN-EMBER-1 followed by a resident byte, revision byte and the entire eight-bit program. E1, 31 and 24 are the earlier resident values, expressed in hexadecimal. For a cue j, take the two bits starting at position 2j of the last byte. Only code 01 asks. Program 24 asks on cue 01. Program 21 asks on cue 00. Both gates read the same constant they execute. The synthesized implementation may simplify the expression into gates.

The two units in the example can share one model descriptor. The personalized die tag remains a separate trusted binding from the earlier work. A replaceable helper has a separate reference in the frozen slot. It cannot populate the resident field. A new helper can be approved in another slot without changing the silicon tag. A change to any frozen field invalidates the old approval under this policy.

The small program fits in its own descriptor. For a large replaceable model a fixed identifier describes a design or resident role. It cannot by itself establish what weights were loaded or which external helper ran. That requires a separately trusted model-loading and execution path. The mask value is public and repeatable.

## Timing and the late veto

The 128 boot edges send the tag most significant bit first. The local panel supplies its expected bit on each edge. A mismatch blocks that boot until reset. The four-edge schedule then repeats. There is one writable software bit and one serial output. The full module also has eight other input bits and two local outputs.

1. **Offer.** A current slot, matching tag, requesting resident, software offer, no stop and low grant record a route. Software is sampled only here.
2. **Review.** The host reads the route. The local panel must now supply fresh approval. The review still happened if later vetoed.
3. **Spend.** Approval and currentness must hold and stop must remain clear. The local executor can sample one spend pulse here.
4. **Report.** Return the saved result and clear the slot state. There is no automatic retry.

The edges are abstract handshakes in the fixture. A person would need an independently paced review interval. No human reaction time or chip clock timing is inferred from them.

## Unresolved

An old pulse aligned to a fresh slot and a new pulse can have exactly the same electrical trace. The one-bit caller cannot prove which history occurred. With a grant for the wrong turn the controller blocks spending. With a valid new grant and identical local inputs PECAN cannot tell which pulse triggered review. Require a trusted local proposal source or a larger identity-bearing exchange if intent freshness itself matters. A trusted controller must keep exact bindings stable and retire grants across retries, resets and power failures. A crash after a spend pulse can leave both the durable budget and the effect uncertain.
