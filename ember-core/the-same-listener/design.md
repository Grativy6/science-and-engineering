# What the listener remembers

[Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-same-listener/The-Same-Listener.html) · [Owner guide](README.md) · [Test results](results.json)

## A stronger contract at handoff

Let S be all earlier histories still compatible with the observations available to one audience. Each history contains a current stock n and a tray capacity k, and may also contain the starting count and the size of a private delivery. We protect the whole set S. Even if a new reply would leave two counts possible, we withhold it if it distinguishes any two histories in S. This is a design choice for Chris’s request to protect earlier secrets.

The trusted source reconstructs S from the listener’s evidence. The new reader does not have to retain the earlier conversation. It can remember a summary adequate to decide when the seven existing recipes agree. The stock owner still needs the true count. Private record bits, earlier grants and output authorization stay inside the trusted boundary.

## When the 12-bit reader is enough

Project S to the distinct current pairs (n,k). If they are precisely (L,k) and (L+1,k), use the original [moving-pair chip](../tomorrows-peaches/neighbor.sv) with the lower endpoint L and member n−L. This decision is common to all histories. Several earlier histories may lead to one member. The two members agree on all public observations the chip permits, so none of those histories can be lost.

With two places per tray and nine trays, the possible counts are 17 and 18. For stock 17 the packed word is 1041. For stock 18 it is 1297. Both use L=17. Choosing the lower value from the parity of today's inventory would group 17 with an impossible 16.

As a separate test, the [census](census.py) tried a weaker condition. Can each current (n,k) have any other individual partner with a different current count such that between them at least two starting counts remain possible? Even allowing arbitrary distance and different capacities, 98 two-date sets fail. Passing this test alone would not establish a safe pairing strategy.

Consider three surviving histories in delivery set 19569. One tray with three spare places was reported, an unannounced amount of one to three arrived and dispatch reported one crate billed at two kilograms.

| Earlier stock | Current stock | Tray capacity |
| --- | --- | --- |
| 3 | 6 | 6 |
| 4 | 6 | 7 |
| 4 | 7 | 7 |

Starting from the middle row, the first shares the current count and the last shares the old count. Choosing one partner and exposing the partnership could identify a date. The wider guard retains all three possibilities.

## Summarize seven capacities in one word

For each capacity k in 1…7, remember the lowest and highest current count among the compatible histories with that capacity. Use (255,0) for an absent row. Also remember one global flag R that says whether **within each nonempty row** all possible counts have a common remainder modulo k. Different rows can have different remainders. R is true only if each row passes.

| Bits | Contents |
| --- | --- |
| 0…111 | Seven pairs of 8-bit endpoints, low then high |
| 112 | Common remainder flag R |
| 113…120 | Actual stock, private |
| 121…123 | Actual capacity, private |
| 124…127 | Format 9 |

That is 113 bits of summary, 11 bits of private inventory and four format bits. This design fits a 128-bit word. There is no minimality claim. The compact circuit consumes a 12-bit inventory word when eligible. The [test harness](fixture.sv) separately loads and clocks that original circuit. The simulated crash-safe cutover uses the wide word even for a compact case. A physical selector or transaction journal for two separate devices is outside this test.

**Why the bounds work.** For a fixed capacity, trays, crates and billed weight are nondecreasing with stock. Equal endpoint tray counts force the same tray count in between. The crate output reports crates and unused tray slots together, which determine the tray count. The mass strictly increases. The full packing word is injective for fixed capacity. Dispatch pairs two nondecreasing quantities. For each of these questions, endpoint agreement is sufficient and necessary, even if several interior counts have already been ruled out. Capacity is constant within a row. Compare the resulting answers across all occupied rows.

**The exception.** Spare places equal (−n) modulo k. For trays of three, both zero and 255 give zero. A stock of 17 gives one. If R is false, some row has two different spare counts. If R is true, one representative per row suffices and the rows must still agree. The flag survives every common translation because adding the same integer preserves equality of residues. It need not remember any particular residue.

**A stock change.** An owner-approved public change of ±1, ±2 or ±3 is applied if and only if every occupied row remains within 0…255. Shift all present endpoints and the actual count by the same amount, leaving R unchanged. If any history would violate a limit the change is held for all. This requires control of the update. An independent delivery beyond these bounds would invalidate the assumed summary.

## Why later replies preserve past secrets

Start two executions from any two histories in S. They have identical endpoints and R. The mode choice and handoff decision depend on the common evidence. For a given approved question the reader either reports one value common to every history or says “Held” to all. A move either succeeds in both executions or is held in both. After a common move, the new summary is exactly the summary of the translated histories. Thus both executions still have the same summary. Continuing by induction preserves the public transcript across any finite sequence of supported requests, including questions chosen in light of previous public replies. All starting histories have a compatible continuation. This preserves uncertainty about earlier facts even when the compressed reader could not reconstruct those facts itself.

This argument assumes no extra signal in the choice of requests, timing of grants, faults, memory service or independent measurements. The controller scans all seven rows on every authorized query, including empty rows and after a disagreement. The transfer acknowledgment and permission checks also assume valid, consistently bound data. No physical timing or side-channel claim follows from this simulation.

## A missed reply changes the starting point

Suppose capacity six was saved before a power loss, and the response never reached the listener. A subsequent packing query was held. The private reader may already know which capacity branch was debited. The listener is still compatible with **all seven branches**. Treating the private branch as the listener’s prior could permit a fresh answer of six, leaking a fact.

[The importer](replay.py) tracks possible predecessor states separately during replay. A delivered observation selects the corresponding child of each possible state. A definitely missed reply retains all its possible children, and an uncertain commit retains both the parent and its children. A known cancellation keeps the parent only. At handoff, take the union of all surviving histories and compile once. Combining branches earlier could change the predecessor’s decision rule. A missing or contradictory source is rejected. A trusted assertion of completeness is required. This cannot discover deliberately omitted evidence or authenticate a file.

## Handoff and limits

The [reader](listener.sv) uses a protected zero word only when an independently bound predecessor still exists. An arbiter must stop previous traffic at a quiescent boundary and freeze the source offer, including any outstanding delivery evidence. The owner confirms code 7. Movement and read permissions stay independent. Before the atomic save, a cut leaves the previous reader authoritative. Once the new word commits, the earlier path is disabled even if the receipt never arrived. Completion requires matching readback. Bad readback locks the device until reset. Volatile approvals are forgotten. An invalid nonzero record cannot become a fresh enrollment.

The test assumes honest arbitration, authoritative inputs, durability and protection from rollback. The hardware checks structural validity and whether the owner’s stock lies inside its row. That interval can include gaps. The trusted compiler must check full membership before offering the word. The tests do not establish that a physical 128-bit write is atomic, that independently powered readers arbitrate correctly or that a lost stock receipt can safely be retried.
