# What the listener can work out

[Play the experiment](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-second-answer/The-Second-Answer.html) · [Return](README.md) · [Closure checks](closure.py) · [Chip](second_answer.sv)

## The contract

Fix an audience, a policy version and one inventory. The secret is the exact fruit count **n** in 0…255. The tray capacity **k** in 1…7 can also be unknown. Every one of the 1,792 pairs starts possible. The listener knows the recipe, decision rule, requests and public responses. Their next question may depend on everything they have heard. A request, approval, revocation or outage cannot itself be a secret-dependent signal. There is no other view of this inventory.

The guarantee is that at least two **different fruit counts** remain possible. Two ways to pack exactly 17 peaches would fail. Even a successful decision can disclose a range, the answer to a yes/no question, or a very strong hint. This experiment gives no probability bound.

The gate sits after the original purpose checks. The selected recipient in this bench sees one stream aggregating all seven routes. The two unrelated milk outputs are excluded. The owner may explicitly allow a capacity statement. Packing permission alone cannot enable it. Packing, trays and spare use the original packing recipe, with separate confirmation of the exact requested projection. The other three tools retain their original computations. Each required ingredient must stay permitted through delivery.

## A small complete model

Use the earlier recipe values of two trays per crate, 150 g per peach, 40 g per empty tray and 125 g per empty crate. Let **t = ⌈n/k⌉**, **s = kt − n**, **c = ⌈t/2⌉** and **w = 150n + 40t**. The release words are public only if approved and cleared.

| Request | Meaning | Internal word |
| --- | --- | --- |
| Capacity | Places per tray | k |
| Packing | Trays and spare places | 256t + s |
| Trays | Tray count only | t |
| Spare | Empty peach places | s |
| Crates | Crates and empty tray slots | 256c + 2c − t |
| Mass | Grams before crating | w |
| Dispatch | Crates and billed kilograms | 256c + ⌈(w + 125c)/1000⌉ |

Each word fits 16 bits. The largest tray count is 255, the largest crate count 128, the largest mass 48,450 g and the largest bill 65 kg. The chip sends a separate held flag, with a zero payload when held. An approved zero remains distinguishable from a refusal. Unapproved requests receive no pulse. The recipient does not learn the saved ID, the draft, a reason, or which private table entries were read.

## Build the response rule before selecting the actual answer

Let **S** contain precisely the inventories consistent with the visible history. For question **q**, partition S by the raw answer. Each part is a group of inventories that would give the same answer.

1. Keep every part with at least two distinct counts eligible for exact release.
2. Combine every other part in one “Held” group. A refusal is itself an observation.
3. If the combined group contains only one count, add the eligible part with the lowest numerical answer to it. This public tie rule is deterministic. A different choice could be more useful.
4. The actual inventory selects one of these public classes. Save **that entire class** before emitting its exact word or the shared refusal.

**Why step 3 always works.** The parent has at least two counts. If all rejected parts together cover only one, some other part must exist. All remaining parts already contain at least two counts. Adding any one whole part suffices. Exact responses still have distinct words and the refusal gets its own visible code. The tie rule never depends on a private choice within a part.

**Why longer histories are covered.** The initial set has 256 different counts. If a transcript leaves set S and the listener chooses the next question, every world in S is evaluated under the same partition. Hearing any particular reply leaves exactly the associated part. Step 3 ensures every nonempty part has at least two counts. This proves the invariant by induction over arbitrary finite transcripts, including repeated and adaptively chosen questions. The [finite check](results.json) establishes that this implementation closes under every question and observable answer on the stated domain.

## Three ways to fool a simpler rule

**Remembering just the previous reply.** With 17 peaches and six places, the three answers are six, three and one. The pair (capacity, trays) leaves six counts. The pair (capacity, spare) leaves 42. The pair (trays, spare) leaves six. Every order allows the first two and holds the third. A check against each previous answer individually would miss the disclosure.

**Treating silence as invisible.** With a known capacity of six, only zero peaches need zero trays. All positive tray counts have multiple possible totals here. Refusing the one unique answer would identify zero. Folding the first positive tray count into the refusal leaves 0 through 6. It costs some useful replies. The compiler made 2,239 such repairs across all states and questions.

**Forgetting the refusal.** One peach with a capacity of seven produces the packing word (1,6). The first packing refusal leaves 148 counts. Among one-tray orders, the only count left after that refusal is one. Forgetting the refusal would let “one tray” through. The retained controller refuses again and leaves 147 counts. In 1,416 reachable state/question rows, hearing a refusal shrinks the set of possible inventories. Both the exact and the held branches need memory.

## What is baked in

[knowledge.py](knowledge.py) starts at ID 1, canonicalizes a set by its sorted inventory indices and explores to closure. ID 0 is unprovisioned. A root with a new ID is never allocated by a request. The direct ID encoding needs 13 protected bits for 4,117 states. Minimality is open. That figure excludes the inventory, approvals, trusted audience binding and atomic storage machinery.

A read-only table shared by all sessions using this exact policy stores 28,819 six-byte headers and 29,181 four-byte exact entries. Total **289,638 bytes** (about 283 KiB). Each header gives a half-open range and a default refusal destination. Only possible raw values from the fixed internal snapshot are in scope. There is no caller-supplied raw answer. The largest exact range has 407 entries. Nine padded binary-search probes suffice, since each miss halves the remaining length rounded down. The owner bench supplies the ROM and retention word. Memory bandwidth, area and cycle time are unmeasured.

[second_answer.sv](second_answer.sv) builds a typed bank and instantiates the prior librarian, whose intermediate strobes stay private. The original library outputs must have no other path to the household. A separate owner statement of capacity uses its own gate. The reader latches the exact request, checks an independently confirmed route, checks continuing rights, commits the destination word and waits for readback. With immediate acknowledgment, the sole reply pulse is 14 rising edges after confirmation for both releases and refusals. A changed inventory during processing, lost binding, withdrawn right or stop blocks delivery. Invalid memory codes cannot start a consultation. Memory integrity and protection against replacing a valid code with an older valid code belong to the fixture.

## Outages

For a single atomic transition the old word can survive before commit. No new answer has reached the recipient then. After commit, readback must succeed before any visible reply. If the answer arrives, the correct narrower class is already durable. If the answer is lost, the device may remember more than the listener. On reboot all unfinished work is discarded and the next request needs fresh approval.

For a missed delivery the observer must consider a **union of possible saved classes**. For each surviving class a later observation selects either an entire protected child or nothing. The union of any nonempty collection of those children still has at least two counts. This reasoning also permits several missed deliveries with a common, secret-independent outage schedule. The viewer tracks a hidden ID separately in every candidate inventory to display that union. The conservative cost is that PECAN can refuse an answer that would still be safe for the actual listener.

If a reboot restores a fresh root even once after capacity six was delivered, the same audience can receive (3,1) from the new root and recover 17. Two nominally separate recipients comparing notes have the same problem. A truthful non-rollback store, a stable audience, protected internal traffic and a frozen inventory are essential assumptions. The test fixture only simulates them.

## Unresolved

Can a household share just enough history to cover listeners who sometimes compare notes, while allowing more useful replies than a single ledger for everyone? A second question is what can carry over when the fruit count changes and the listener knows something about the change.
