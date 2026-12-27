# Protecting a count after it changes

[Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/tomorrows-peaches/Tomorrows-Peaches.html) · [Owner guide](README.md) · [Results](results.json)

## What is protected

One shared audience knows the rules, approved questions, public stock events and observed responses. The goal is to leave at least two distinct possible values of the stock **at every protected date**. Many histories with the same count do not qualify. This is a possibility guarantee. It gives no bound on probability, partial information or the usefulness of a guess.

The initial set must match the listener’s knowledge. The choice of queries, timing of external events, owner decisions and faults must carry no private clues except the declared inputs. Questions can adapt to the public transcript. The formulas and units are [the seven established questions](../the-second-answer/design.md). The arithmetic comes from [The Lending Library](../lending-library/recipes.sv). The benches supply scripted or terminal requests in Ember’s place. An independent owner confirms them. No model executes a movement or alters the policy. The browser simulates approval with buttons.

## 1 · One delivery, two protected dates

A possible history has starting count x in 0…252, capacity k in 1…7 and, once the delivery occurs, amount d in 1…3. Every initial inventory has room for every allowed delivery. This prevents the mere success of delivery from ruling out high starting counts. If d is announced, extend each possibility with that amount. If the listener only knows that one to three arrived, extend each with all three amounts. The new count is x + d. Preserve the connection to x and k.

[The software guard](harvest.py) partitions the surviving histories by their raw answers. An exact answer may leave only if the group contains at least two starting counts and two present counts. Combine all failing groups under the single observable response “Held”. If this combined response would identify either date, add the lowest remaining exact answer group to it. This tie rule is public. If a repair is needed there must be an eligible group, since the parent itself satisfies both support conditions. Adding one eligible group suffices.

Each observer update is the complete set of histories that would yield the same observation. No conclusion is drawn from a private cause for the refusal. The initial set satisfies both conditions. A delivery with the stipulated headroom preserves them, and every subsequent visible class satisfies both by construction. Induction applies to any finite number of adaptive questions and at most one such delivery. [The enumeration](audit.py) closed under all applicable announcements and replies and independently compared the response groups using bit sets. The rule is conservative and makes no claim of maximizing the number of disclosures.

**Backward disclosure.** Yesterday’s report was three trays and one spare place. That leaves 5, 8, 11, 14, 17 or 20 peaches. After an undisclosed delivery of one to three, the listener cannot pin down the present count. Telling them capacity six would leave three present counts but specify exactly 17 yesterday. The two-date check holds it. If the delivery is announced as exactly two peaches, the same capacity would identify both dates and even the current-only check catches it.

**Scope of the computation.** There are 1,771 possible starting inventories and 5,313 possible extended histories. The 110,893 reachable sets include the early and later phases. A flat ID for them fits in 17 bits. The exact study computes sets in software. Those 17 bits would still need a policy implementation and protected input values. We did not build that circuit. The hidden delivery size must stay hidden unless the listener can safely learn it. A later independent invoice would change the information assumptions.

## 2 · A rolling alternative for many changes

For a new audience, assign each initial even count and its successor to one pair. Keep the capacity fixed and public. Store a lower count L and a private bit m selecting the actual inventory L + m. Both histories must initially be feasible for the listener. This condition can fail after earlier disclosures. There is no permission to reinitialize a listener who has already heard a different policy’s replies.

| Bits | Meaning | Condition |
| --- | --- | --- |
| 11…9 | Places per tray | 1…7, zero is unprovisioned |
| 8 | Private member m | 0 lower, 1 upper |
| 7…0 | Lower count L | 0…254, 255 invalid |

The [clocked reader](neighbor.sv) checks the actual named job, current ingredient permissions and matching owner confirmation. It instantiates two copies of the Library policy and arithmetic. A query returns the exact answer if both agree, otherwise “Held”. The physical model includes a private output for the owner’s inventory, which must never be routed to the recipient. The 12 bits cover the stock record only. Protected storage, reader binding, grants, logic gates and temporary control registers are separate costs.

A public request to add or withdraw one to three peaches moves L by the same amount while keeping m. The change must fit for **both** possible inventories. A permitted move that would put L outside 0…254 returns “Held” and does not change the stored word. Rejected moves may reveal a boundary, but the two histories agree about that boundary. For example, when the pair is 0 and 1 a withdrawal of one is held even if the real count is one. This contract requires control over whether the movement happens. It cannot make an independently observed physical event disappear.

**Why the same private bit works over time.** Couple two histories by starting them at the two different members of the same pair. They share capacity, lower count and every public control. Both calculate the same pair of possible answers, hence give the same exact answer or refusal. On an accepted move both shift by the same amount. On a rejected move both stay put. Their actual counts differ by exactly one at every stage. Assuming the same public fault schedule and atomic outcomes in each history, a reboot retains the same relation. By induction neither member can be eliminated by any finite public conversation in this model. The circuit can refuse an answer that an observer tracking every history could safely hear. That is the price of keeping a fixed witness.

**Why recomputing parity fails.** With capacity six, a released three-tray answer under the initial paired rule leaves 14, 15, 16 or 17. The pairs crossing the boundaries at 12/13 and 18/19 would have been held. A public +1 takes those candidates to 15, 16, 17 or 18. If we now pair each count afresh, only 18 gets a refusal on a second tray question. That refusal identifies today’s 18 and yesterday’s 17. Keeping 16/17 together as 17/18 lets both truthfully answer three.

**Why 12 bits suffice and are necessary here.** All 255 lower values, two members and seven capacities are reachable. Even bases are initial, and every odd base can follow a +1 from the preceding even base. The resulting 3,570 states fit in 12 bits. Distinct capacities can be read by an approved capacity request. Distinct actual counts must be recoverable by the owner. For the same capacity and actual count, two possible lower bases differ by one. Repeated approved withdrawals of one eventually produce a rejection on the smaller base and a success on the other. Thus the implemented behavior distinguishes all the states, and 11 bits would not suffice for a self-contained record with these exact operations and no other stored context. Different operations, fixed external capacity or a different protection criterion can change the bound.

## Power and observation

The memory fixture snapshots the current word, accepts only one confirmed operation, waits for a write acknowledgment and checks readback before emitting a success. Failed readback locks the controller until reset. It cannot repair compromised persistent data. A cut before commit leaves the old word. A cut after commit can leave the new one without a visible receipt. Fresh controls must be neutral before rearming. This is a transaction model for a stored number. It makes no exactly-once promise about a conveyor, a physical deposit or an owner’s retry.

The [two-reader check](lockstep.sv) supplies complementary private bits with shared base, capacity, controls and write acknowledgments. It compares public outputs, the write enable, and the relation between the proposed writes on each sampled step. The [solver run](compare_rtl.py) checks eight samples with reset low at the first sample. Two further checks show a released three and a write acceptance are reachable. This bounded hardware check complements the unbounded argument for the abstract action model. It does not establish the behavior of arbitrary physical timing, side channels or all infinite RTL traces.

## Unresolved

Can PECAN move an existing audience into a small rolling representation once they have heard earlier answers? The remaining possibilities may have gaps. A new neighbor that contradicts an earlier reply offers no protection. A second question is how to match an acknowledged stock update with a physical movement when power fails between them.
