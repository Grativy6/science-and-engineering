# What can the reader prove?

[Viewer](The-Last-Copy.html) · [Circuit](last_copy.sv) · [Symbolic checks](proof.sv) · [Evidence](MAP.md)

## The question to answer before wrapping

An old G1 could become valid again once its generation also returns to zero. The useful question is whether any **previously issued request** can still arrive through a path that is accepted after reuse. Two newly issued requests can legitimately contain identical bytes. An unreachable backup can contain the question forever without being able to spend a grant. The risk is a retained packet with a route back.

We model six storage locations. Each holds one present bit, a 37-bit source label and thirteen 9-bit symbols, totaling 155 bits. The label covers the generation, reader fence and original seat ticket. For this trial the receiver is reader A, seat index 1, module slot 1, binding 1, amber. The same public synthetic ASK symbols are used on both sides of a wrap.

## What must be inside the boundary

1. The current protected source is the only way to create new labeled packets. The label is attached during the live turn. No raw label input is exported to the motherboard.
2. A relay can choose a slot, copy it into any subset of the six, delay it, or ask for delivery. It cannot manufacture an outside packet. The serializer reads its selected slot directly. It has no independent payload cache. Writes to the bank are excluded during delivery.
3. The controller owns the write paths of the stores. It can stop the source, exclude every writer, reset the receiving gate and check all locations. Presence and readback must be truthful. The six durable slot images survive resets. In this model erasure changes a slot to zero at a successful edge. No retired image can later be restored by a mechanism outside those paths.
4. The generation word is a separate atomic, non-rollback store. Writes cannot complete late after reset. The output and panel are independently protected as in [This Turn Only](../this-turn-only/design.md).

These assumptions are part of the engineering design. A remotely reported empty flag or a software list of registered devices cannot by itself establish them.

## The instant of reuse

The reader finishes its live transaction first. A full terminal word alone is insufficient because grant G15 may still be active. A protected recycle action takes effect only at rest. The fence has priority over traffic on that same edge.

With the fence held, the gate is in reset. Each slot receives an erase and a separate readback. A missing participant, failed readback or loss of the terminal condition prevents the write. The final ordinary seat position for generation 65,535 is zero. The [counter encoding](../sixteenth-turn/design.md) makes this the starting position for generation zero as well.

The decisive event is the **generation write edge**. At that edge all six stores must be online and observed zero again. All six readbacks must belong to the current sweep. Traffic is blocked. A durable generation write with these conditions is the wrap. The reader then checks the new word, discards the temporary evidence and waits for neutral controls. The next use requires new human approval.

A cut before commit preserves the old generation. A new sweep must start over. A cut after commit leaves generation zero with the stores already empty. The reader must rearm and cannot infer approval from reset. There is no transferable all-clear certificate that software can play back later.

## Why clearing works in this model

Pick any successful wrap. Imagine a test observer marking each nonempty packet created before that wrap. Copying transfers the mark. An erase removes the mark. A fresh source write after the chosen wrap is unmarked. Marks are never supplied to the hardware.

A marked slot always has at least one nonzero bit. At the wrap all six slots are zero, so there are no marks. During isolation the reader cannot hold an old pending delivery. After the wrap an erase creates no mark, a fresh source supplies none and a copy can only propagate a mark from an existing slot. It follows by induction that an old origin cannot reappear.

Yosys proved this invariant by temporal induction on the six actual buffer arrays and their barrier, with an arbitrary watched wrap. The symbolic model allows arbitrary new bit patterns and multicast choices. Their classification as fresh or copied is a premise. It proves a statement about **origin under those transitions**. It does not prove the real inventory complete, that an untrusted sender is fresh, or that a physical medium erased every remnant.

A separate solver run reached a formerly full store, a successful wrap and a later new write. Another checked erase strobes and readbacks over 32 clock samples. Neither finite query is labeled an unbounded check. The integrated Verilator and Icarus trials test the surrounding gate separately.

## The seventh copy

The negative control keeps another packet outside the reader’s view. Both histories produce the same sampled 64-bit observation vector on edges 0 through 20. The hidden packet cannot affect any of these observations. After the wrap and a fresh approval, the testbench deliberately restores it into the spare slot. That injection breaks the stated storage contract.

| History | Earlier question displayed | Current question displayed |
| --- | ---: | ---: |
| All returning copies controlled | 0 | 1 |
| Unobserved backup restored | 1 | 0 |

A reader restricted to the shared history must make the same wrap decision in both worlds. Waiting longer cannot help if the outside packet may remain hidden arbitrarily long. Nor does randomizing the decision provide a guarantee. To permit exact reuse, either control every route by which an old packet can return or establish independently that an omitted route cannot deliver one. Otherwise refuse reuse or keep a distinguishing identity that has never been reused.

## Unresolved

A real system with a replaceable reader needs a way to keep a detached device from coming back with replayable state. The next engineering question is how to make a permanently excluded device harmless even when its storage cannot be read or erased.
