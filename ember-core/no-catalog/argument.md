# The bit count without a directory

[Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/no-catalog/No-Catalog.html) · [Owner guide](README.md) · [Test results](results.json)

## 1. Two different questions

The earlier 24-bit lower bound is for two specific families of histories and the stock positions reachable from them. The general problem allows **any prior set** of possible inventories with at least two distinct counts. In both versions an inventory is a stock of 0 through 255 peaches and a tray capacity of 1 through 7. The actual owner inventory is a member of the set. The owner must recover both values. There is no other durable per-audience information available to a decoder.

Keep the entire listener’s uncertainty after handoff. A question is answered precisely if every inventory agrees, otherwise the reply is “Held”. Owner and fact permissions still apply. A public addition or withdrawal of one, two or three either moves the entire set or is held for everyone if any possible stock would leave the range. These rules must match after any number of legal operations. The only questions are the seven in the earlier study.

Let B be the smallest count and W the difference between largest and smallest. Write possible inventories as (B+r, k). Each capacity has relative minimum and maximum l and h. B may move through 0…255−W by unit steps. The relative shape, actual owner offset r and capacity k are invariant. The formula for trays is T = ⌈n/k⌉ and the number of spare places is kT − n. Crates report both c = ⌈T/2⌉ and 2c − T. Mass is 150n + 40T grams. Dispatch reports c and ⌈(150n + 40T + 125c)/1000⌉.

## 2. A lower bound for the general reader

Use only widths **13 through 255**. Let m be the least of at least two allowed capacities, and L their least common multiple. Enlarge this set of capacities to all divisors of L from m through 7. For a phase P in 0…L−1 include **every** relative inventory (r,k) with 0 ≤ r ≤ W and r + P divisible by k. Require both 0 and W to appear. Every included capacity has at least two counts because the interval has at least 14 integers.

At position B, each k yields spare count (P−B) modulo k, using nonnegative remainders. All agree exactly when (P−B) modulo L is below m. When this happens, all candidates give the same truthful answer. No assumption about the other questions is needed to distinguish the states.

For every width, [lower.py](lower.py) computes this visible answer-versus-hold pattern by comparing the remainders for the individual capacities at every legal position. It merges identical patterns **at the same width** and unions their compatible owner slots. It counts each distinct slot just once per pattern, multiplied by the 256−W positions. This prevents two descriptions of the same witness from inflating the bound.

Why are the counted states distinguishable?

- Different B values are separated by repeated withdrawals of one. At the same B, different widths are separated by additions of one.
- At the same B and W, different patterns are separated by moving to any position where the patterns differ and asking for spare places.
- At the same B, W and pattern, different slots have distinct private owner count or capacity.

All counted states are legal under the general prior contract and reachable by moving within their width. Extra distinguishable behaviors from other questions could only add requirements. The finite count gives **224,733 width and pattern combinations** and **4,473,536,784 distinguishable states**. This exceeds 2³² = 4,294,967,296 by 178,569,488. A fixed-length self-contained general reader therefore needs at least 33 bits. The counting program uses sets to verify the bound. They are absent from the reader.

## 3. How to count forward and backward without a table

[arithmetic.hpp](arithmetic.hpp) generates consecutive blocks in a fixed order using loops over integers. Each block describes a rule, its legal or conservatively overestimated number of owner slots, and a stride for the position. Each owner interval begins at a running total. Enrollment encodes its first location plus B. Decode walks the same generator and keeps the rule for the interval containing the number. Code zero is reserved. Some descriptions overcount the possibilities, which is harmless for an upper bound. Use only correctly enrolled, integrity-protected words. Passing an arbitrary integer within the numerical bounds is not validation.

This is enumerative coding. The reader does **not** regenerate the old catalog of observed histories. The generator counts formula parameters. Its live scratch space is bounded by the seven capacities and the short arithmetic sequences below. It retains no list of blocks or answers. After cold load, a movement changes the number by exactly the signed change in B. The online circuit needs only the working parameters and the current number. All numbers below include owner slots and repeated stock positions.

| Rule | Allocated positions in the general format |
| --- | ---: |
| Always held, one capacity, or one capacity with common spare count | 59,404,800 |
| Common mass | 28,901,376 |
| Tray and spare agreement at possibly different positions | 500,747,776 |
| Only periodic spare answers | 4,547,463,040 |
| Wide tray agreement | 884,121,856 |
| Narrow tray or dispatch agreement | 969,629,234 |
| Spare and dispatch agreement without tray agreement | 442,902,245 |
| **Total** | **7,433,170,327** |

The total plus the blank code is below 2³³. Every emitted key selects one rule, a private member and a position. The coverage argument below shows why every valid prior can be encoded. The verified generator count and section 2 give matching 33-bit upper and lower bounds under the general contract.

## 4. Why the rule families cover all priors

The compiler asks which questions can **ever** be answered as B moves. If a rule does not enable a question, it remains held. When the rule permits release the exact word comes from the actual inventory. A returned word never needs to be stored.

### Single capacity, no agreements, and two elementary implications

With known capacity, the extreme counts alone determine agreement on every question except spare places. For spare places keep whether all counts are congruent modulo that capacity. A full packing report is possible precisely when trays and spare places agree at the same position. The crate report and tray count determine each other. With two or more capacities, the capacity question is always held.

If W ≥ 7, dispatch cannot be unanimous. Even if the crate counts agree, the extreme inventories then differ by at most one tray and their gross weights differ by at least 150W−40 ≥ 1,010 grams. Two such weights cannot be billed as the same whole kilogram.

### Mass and joint tray/spare families

If mass can agree, each capacity contributes only one stock at that position because its mass is strictly increasing. The capacity mask and the stock at the largest capacity recover the common mass g. For any active k, recover T = ⌈g/(150k+40)⌉ and n = (g−40T)/150. Normalize to relative positions. Save the actual member by its ordinal among the capacities.

Otherwise, if trays agree somewhere and spare places agree somewhere, each capacity again has only one count. All its counts must lie within one tray interval and be congruent modulo k. Let t be a common tray count, and let Δ be the displacement from that position to any subsequent or previous simultaneous fill, modulo L. A simultaneous fill exists algebraically by adding the common spare count to a position of spare agreement. It need not be a permitted physical movement. The count at t is kt − (Δ modulo k). The capacity mask, t and Δ recover the full shape.

### Periodic spare answers

If only spare places can agree, a common spare answer implies a simultaneous fill phase P modulo L. A position allows the answer exactly when (P−B) modulo L is less than m. The phase is selected from the first observed agreement by adding the spare count. The allowed owner slots are precisely offsets r with r+P divisible by a candidate capacity. Include all capacities between m and 7 dividing L for this overestimate, requiring that both extremes can exist.

The visible intervals end at P, P+L, … and start m−1 places earlier. Since L>m there is no interval ending before P that reaches the nonnegative range. If no second interval reaches 0…255−W, replacing L with the least common multiple of **all** integers m…7 adds no visible interval and retains every actual slot. This avoids redundant descriptions.

### Spare and dispatch, without trays

Here W ≤ 6. A common crate count c puts all counts of each capacity k in an interval of length 2k. Congruence for spare places leaves at most two values, k apart. Enumerate the active capacities, phase, width and single or paired offsets in that congruence class. Keep shapes reaching both extremes and allowing a common crate count. If p and q are the smallest and largest capacities, 2(c−1)q + 1 ≤ 2cp + W, so c ≤ 9. Each emitted rule recovers the actual rows for all queries.

### Two short arithmetic boundaries

The remaining cases have no common mass or spare response. Write p and q for the smallest and largest capacities and let d=q−p. To give tray count t at position B it is necessary and sufficient that

    1 + max_k ((t−1)k − l_k) ≤ B ≤ min_k (tk − h_k).

For a common crate count c, substitute 2c−2 and 2c for the two slope arguments. Define

    α(j) = min_k [(q−k)j + l_k]
    β(j) = min_k [(k−p)j + W − h_k].

Both begin at zero. As minima of affine functions with nonnegative slopes at most d, they are nondecreasing and concave. They are integer-valued, with nonincreasing first differences. Both are bounded by W. When W ≤ 6 they reach their final values by step W. The left boundary is j q + 1 − α(j) at the left argument. The right is j p − W + β(j) at the right argument.

If c is common, the lightest gross weight occurs at the lowest stock with the **largest** capacity available there, the heaviest at the highest stock with the **smallest** capacity there. One more peach outweighs the maximum one-tray difference. Store those capacity offsets from q and p. Each is at least its associated first boundary value, and a first value of zero forces a zero offset. These tests decide dispatch exactly. The owner stock offset and capacity complete the record.

### Wide tray intervals

For W ≥ 7 only trays and the equivalent crate word remain. Use the first position X of a common tray count t. It must be positive because position zero contains both zero stock and a positive stock. At X define the left and right slacks of each row as follows.

    a_k = l_k + X − (t−1)k − 1
    b_k = tk − X − h_k.

Both are nonnegative and a_k + b_k ≤ k−1. At tray count t+j the accepted displacement from X lies in

    q j − A(j) ≤ B − X ≤ p j + C(j)
    A(j) = min_k [(q−k)j + a_k]
    C(j) = min_k [(k−p)j + b_k].

Again the sequences are concave and nondecreasing. A(0)=0 by the first-position choice. Their bounds are q−1 and p−1. The indices with a nonempty algebraic interval form a consecutive prefix by concavity. Let r be the last, ignoring the physical right edge. Then r ≤ floor((p+q−2)/d) ≤ 11 and dr ≤ A(r)+C(r) < d(r+1). The strict inequality follows because the next index fails and the sequences cannot decrease.

Store X via its offset from (t−1)p+1 and the high count via its deficit from tq. These offsets lie between zero and p−1−C(r), q−1−A(r) respectively by the slack bounds at capacities p and q. The owner selects a capacity k and a spare count between zero and k−1 at X. The generator uses all these upper bounds. This covers every possible wide interval, including one clipped by stock 255.

### Removing the last indexed operation

During generation the small sequences are enumerated as decreasing integer partitions. For the live rule, write f as its initial value and six lengths. Length i counts the initial increments of size at least i. Concavity makes those increments a prefix. Thus

    f(j) = f(0) + Σ over i = 1…6 of min(j, length_i).

All lengths fit in three bits. The active controller uses six fixed minima and additions instead of an index into sampled coefficients.

## 5. When four bytes work

[corpus.hpp](corpus.hpp) discards impossible candidates and reduces owner ranges using the same inequalities in reverse. A proposed set of boundaries constrains the interval of stock values at each capacity. If even the largest compatible intervals do not attain the declared extrema, that description cannot be needed. The specialization also rejects impossible mass and tray anchors and shortens intervals to their legal width.

**One restriction is empirical.** For a spare-only rule with m=1, W>6, a period divisible by seven other than 420, and nonzero phase, require P+W to be divisible by seven. All the earlier shapes passed that rule. It is not a general theorem. For example, the prior (stock, capacity) pairs (0,1), (14,1), (1,2), (6,7) have P=1 and L=14. The four-byte encoder rejects this shape. The general reader returns a held spare reply initially and zero after +1.

The resulting 4,201,456,087 positions fit in 32 bits. Every one of the 25,644 old normalized shapes was checked, including every owner slot and legal translated position. Nothing here precludes a smaller arithmetic code for that narrower domain.

## 6. Engineering boundary

[The C++ cold path](reader.hpp) reconstructs the interval and arithmetic parameters. [The online circuit](gate.sv) takes the volatile parameters from a trusted loader, checks the protected number and private stock, honors withdrawal and controls the public strobe. The two widths use different numbering and must not be interchanged. The firmware version and width belong to the trusted reader configuration. A system mixing formats per reader would need a trusted selector or separately identified storage. A hardware reset must block release until the correct parameters have been regenerated.

The permission gate never treats an ID as authority. A trusted enrollment source must establish membership and record integrity. Candidate ranges contain unused codes. They are not an error-correcting code. Actual storage, atomic write support, power, analog side channels, cycle time and chip area remain outside the measurements. The cold traversal does the same outer enumeration for each record of a given format. This is not evidence of physical constant-time execution.
