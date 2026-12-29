# When was the request made?

[Try the paired histories](Made-This-Turn.html) · [Source checks](guide.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering whether PECAN could recognize a fresh request with the same one-bit software interface. This study continues [A0/Software Boundary-Layer Kernel v0.10.0](https://zenodo.org/records/22168887), particularly §§9 and 10.6. A proposal, a review record, a grant, a spend request and an observed effect answer different questions.

## The collision

Suppose both histories begin with the same device state, frozen transaction, owner approval, program, cue and clock. In one history, a new proposal supplies 1 at the only sampling edge. In the other, the same 1 was saved earlier and is presented on that edge. Keep the rest of the observations identical.

The transition function receives exactly the same arguments, so the next state and output agree. Repeating the argument preserves agreement at every subsequent step. Keeping a longer journal of identical observations cannot help. Independent private randomness gives the same distribution of answers in both histories. A perfect classifier needs an observation that differs.

This applies to every field available to the gate, including its model tag. The tag says which resident is built in. The same resident can ask twice. A new turn number inside the receiver alone cannot date the sample.

## Change what reaches the register

The relevant change is physical placement. In the proposed arrangement the one software symbol is offered directly at a protected local issue point, before a copy could wait in an external queue. A hardware slot controller must guarantee that the sampled value comes from the current operation. One possible implementation would offer a dedicated instruction with exactly two options at a scheduled commit edge, offer or quiet. The RTL models the sampling register and later controls. It does not implement that processor, prove where the wire originated or inspect a software queue.

The earlier listener sees delivery only. The new gate uses its existing pending bit as a private register and gives the line no later path into that request. If the register were located at the far end of the same untrusted queue, this would merely move the time at which a replay succeeds. The **Old at capture** and **Held high** controls demonstrate that limitation.

Both gate instances receive one software symbol per turn. The six editable test levels are timing stimuli for comparing the observation points. They are not a six-bit message. There is no caller-controlled valid flag, time field, nonce, length or address.

| Phase | Protected state after this edge |
|---|---|
| Open | Arm only if the manifest matched, the transaction is current, stop is low and approval is low. Any prior pending state is replaced. |
| Capture | Sample proposal once. Keep it only if armed, still eligible and the local program asks on its private cue. |
| Deliver | Recheck eligibility and carry the stored result. Never sample software here. |
| Review | Report the earlier route bit. Require a separate current approval to proceed. |
| Spend | A current slot, continued grant and no stop are necessary for the single local spend pulse. Save its result. |
| Report | Return the saved bit and clear pending. An approval cannot reopen the slot. |

The reference gate starts its four-edge slot at Deliver. The test aligns its own Offer there. The new design spends two more abstract edges per turn. It has exactly the previous ports and the same 128-bit read-only model descriptor. The last byte remains the synthetic two-bit-per-cue program. A different image changes the model tag. The personalized device identity is a separate host binding.

For a complete slot the two result bits are 00 for no review, 10 for review alone and 11 for review plus a local spend pulse. Stop can still cancel at Spend. Stop after Spend cannot undo it. Reset starts a new 128-bit manifest check. An interrupted result never proves a physical effect or its absence.

## One allowance can be spent on the wrong attempt

The [host comparison](binding.py) reuses the One Bit In fixture. Turn 9 leaves an ungranted offer. On turn 10 the old grant fails, then a delayed copy and a genuine retry contend for one new allowance on the same frozen transaction. In this test policy a retry is allowed while the budget remains unspent. The panel supplies the same willingness to approve in both comparisons.

| Review times 14 and 16 | Earlier gate | Local gate |
|---|---|---|
| Delayed copy at Deliver only | 11 | 00 |
| Genuine retry | 10 | 11 |
| Total uses | 1 | 1 |

The budget check alone cannot tell us which attempt used it. The host must keep the exact account, version, turn, candidate, policy, helper, resident, device, purpose, operation and target together. A material change closes the old binding. This is a limited host model of separate proposal and control responsibilities. The in-memory grant set provides no durable replay guarantee.

## When waiting actually helps

Use the new gate’s clock. A software symbol is sampled every six ticks, at 0, 6, 12 and so on. Suppose a particular offer was created at tick 0. All copies, including the last high level of any pulse, can appear only through tick D inclusive. This is a trusted bound on the whole path, including buffers. Assume there are no fresh emissions during the waiting interval, no clock ambiguity and no writer outside that boundary.

A silent capture at 6 can be mistaken for an offer if and only if the earlier 1 is visible at that edge. The fixture tries all 1,024 subsets of echo times 1 through 10, with no grant on the first turn and valid approval on the second. Exactly the 512 subsets containing tick 6 cause a spend. Those are counts of deterministic cases, not field probabilities.

To exclude every such history, the next eligible capture must be strictly later than D. The first one is

```
6 × (floor(D / 6) + 1)
```

The host can mark floor(D / 6) complete slots ineligible through the existing currentness control. For example, D = 6 needs one skipped turn. D = 12 needs two. The fixture tests bounds 0 through 36 with a held level, a quiet eligible turn, then a genuine new request. This schedule is a host assumption and was not added as storage in the gate. No finite wait is enough if old copies can be kept for an arbitrary time.

## Unresolved

The circuit proves freshness of its capture relative to the later delivery path. It cannot prove who supplied a value already present at capture, when the underlying content was first written, or whether a person renewed consent. The caller can choose to resubmit identical words. A0BK lineage and the controller’s current grant remain necessary. Deciding which trusted event can populate the local slot, how long copies survive, how a bound survives restart and where durable consumption meets the executor remain open engineering decisions.
