# How a use follows a fact

[Play](The-Lending-Library.html) · [Recipe logic](recipes.sv) · [Controller](librarian.sv) · [Checks](MAP.md)

## Twenty bytes of retained facts and policy

Each local slot has a fixed type and a 16-bit record. The low ten bits encode value plus one. Zero means missing, so an actual count of zero is representable. The high six bits are independent rights. Bits 10 through 15 correspond in order to Pack, Crates, Weigh, Dispatch, Breakfast and Shopping. No other destination can be selected. Invalid values, unsupported permission bits and empty slots contribute no rights.

| ID | Fact | Allowed range | Possible uses |
| ---: | --- | ---: | --- |
| 0 | Peaches per full tray | 1–7 | Pack, Crates, Weigh, Dispatch |
| 1 | Peach count | 0–255 | Pack, Crates, Weigh, Dispatch |
| 2 | Trays per crate | 1–8 | Crates, Dispatch |
| 3 | Grams per peach | 1–500 | Weigh, Dispatch |
| 4 | Grams per empty tray | 0–1,000 | Weigh, Dispatch |
| 5 | Grams per empty crate | 0–1,000 | Dispatch |
| 6 | Milk available, mL | 0–1,000 | Breakfast, Shopping |
| 7 | Milk per serving, mL | 1–500 | Breakfast, Shopping |
| 8 | Servings needed | 1–31 | Shopping |
| 9 | Carton volume, mL | 1–1,000 | Shopping |

Ten words take 160 retained bits. The type table, comparators, logic, control registers, outputs, prior three-bit shelf and any physical storage overhead are additional. The bank is a single-owner illustrative household.

## A purpose is a calculation and one output wire

A label alone cannot prevent misuse. The hardware fixes the calculation, its input slots and the destination. A request has no operand list, free-form code, raw read command or alternate return address. Only the chosen output receives a pulse and two numeric fields. Five other ports and the data of a denied request stay at zero. The returned numbers never enter Ember’s prompt or an external actuator.

| Tool | Original sources | Exact output |
| --- | --- | --- |
| Pack | 0, 1 | Ceiling of count / capacity and spare places |
| Crates | 0, 1, 2 | Ceiling of trays / crate capacity and spare tray slots |
| Weigh | 0, 1, 3, 4 | Peach count × unit mass + trays × tray mass, in grams |
| Dispatch | 0–5 | Crates and ceiling of (Weigh + crates × crate mass) / 1,000, in kg |
| Breakfast | 6, 7 | Full servings available and remaining mL |
| Shopping | 6–9 | Cartons needed to cover any shortfall for the requested servings |

For the example dispatch, 17 peaches × 150 g plus 3 trays × 40 g equals 2,670 g. Two crates add 250 g. The separate courier output would report 2 crates and 3 kg. With capacity withheld, neither field is released. No destination receives the weight inputs through the query interface.

## The rule for combinations

Every stored fact has a set of permitted uses. A derived calculation gets the intersection of the sets attached to its inputs. By induction over the calculation, that intersection contains exactly the uses allowed by **every original source**. A shared source that appears twice contributes the same restriction twice and changes nothing. For Dispatch, capacity is needed both for crates and for weight.

The final destination is tested against this intersection. Allowing Pack does not authorize using its output at Dispatch. Conversely a person can authorize an internal Dispatch calculation without authorizing a separate release at the packing screen. No intermediate is cached as a new fact with broader rights. The circuit isolates irrelevant and denied operands before arithmetic.

The independent dependency test specializes each calculation with all inputs exposed and walks the synthesized logic backward. It checks which source words feed actual arithmetic. This catches an ingredient that a permission table might otherwise omit.

## Requests and revocation

1. An idle controller latches the requested tool ID alone. Later changes on request wires cannot retarget it. The panel sees the proposed name.
2. A separate local action confirms that exact name. Neutral controls rearm the panel. A held button at boot or an old confirmation by itself cannot release data.
3. At the final edge the controller checks the current records and the destination again. It emits at most one registered result. A stop or an edit at the edge blocks release.
4. Replacing a value closes all its permissions. The capacity slot can be loaded only from the checked value input. Policy replacement cannot add wire connections. Forget writes zero. Every recognized edit cancels outstanding work, including edits to unrelated slots and same-value replacements. A held command must be released between separate panel actions.
5. Writes serialize. Completion requires matching readback. A mismatch holds the controller. Reset abandons pending proposals and approvals. Only already committed records survive. A stop clamps output. It does not undo a record write already accepted.

The test fixtures assume a private local panel, exclusive memory ownership, atomic word updates, truthful write completion and no rollback. Revocation is durable at the record write. If power fails earlier, the previous word can survive. After recovery the owner must check or repeat that edit. The pending release still cannot resume.

## Where Ember fits

The [integrated bench](library_lab.sv) uses both contexts of the [public synthetic model](../two-desks/README.md). The mailbox reports 12 and 18 peaches, then finishes with symbol 102 or 101. The reader and the learner see the same frozen frame. The learner checks the candidate 6 against an independent simulated count of 24 on four full trays. The owner copies this capacity into slot 0, sets nine illustrative local values and assigns rights separately. A local input of 102 generates the fixed ASK sequence. A local input of 101 stays quiet. The [ROM harness](demo.cpp) contains no trained data.

The four isolated gates receive the same proposal. Their test panels exercise Pack, missing Dispatch permission, full Dispatch permission and a withdrawal at release. Original question-display grants are closed. This uses a checked local copy of one fact plus nine synthetic local entries. No plan result flows into a language model.

## What this cannot promise

Revocation stops a future release through this controller. A recipient can keep an earlier answer. A replay of a cached waybill would still reveal two crates and three kilograms after withdrawal. The controller has no cache replay command. Other software must also respect that boundary.

There is a subtler limit. A person knowing capacity six who receives three trays and one spare place can infer 3 × 6 − 1 = 17 peaches. Control over calculation and delivery cannot guarantee secrecy against deductions or later reuse by a recipient. The experiment does not measure inference leakage, physical side channels, storage endurance or deployed protection.
