# The Last Crate · test two ends of one interval

[Play the bench](The-Last-Crate.html) · [Compact tail](closing.sv) · [Check the runs](results.json)

**Question.** Can we save 77,746 rising edges while keeping one phase lane and the old address order? The compact reader in [Shorter Shifts](../shorter-shifts/design.md) takes 577,745. It spends 242,199 of them in the last stage. The new stage takes 132,292.

## What the counter chooses

The protected word describes a possible set of inventories and the actual owner in that set. Each inventory has a stock and a capacity in peaches per tray. If the stock changes by one, all the listener’s possible counts move together. The same record must still tell PECAN when an answer is safe to release under the puzzle’s rules.

Several descriptions can cover similar inventories. The [original classifier](../no-catalog/reader.hpp) gives priority to earlier descriptions. This experiment preserves the same compact **address allocation**. For a candidate already in the crate search the remaining criterion has two parts.

1. Some permitted base stock must give every possible owner the same number of shipping crates and the same bill in whole kilograms.
2. No permitted base stock may give all owners the same number of trays.

These may be different stock levels. A later tray agreement rules out a crate entry even if an earlier bill matched. Skipping a crate entry does not revoke the owner’s permission or erase their earlier record. The ordinary grant and history checks run as before.

## A case you can count on your fingers

Suppose there might be one peach on a tray of capacity one, or four peaches on trays of capacity two. Each crate holds two trays. At the starting inventory the shipment in both cases is one crate billed as one kilogram. Now add two peaches to both possibilities.

| Smallest stock | Possible counts and capacities | Trays | Shipping |
| ---: | --- | --- | --- |
| 1 | 1 at capacity 1, 4 at capacity 2 | 1 and 2 | 1 crate and 1 kg in both |
| 3 | 3 at capacity 1, 6 at capacity 2 | 3 and 3 | 2 crates, billed as 1 and 2 kg |

The second row settles the matter. A common tray answer exists. The encoder already gave this history the aligned rule. The circuit discards the tentative match at crate-stage edge 24,535. It still recovers the record at ID 59,412,138.

Add one possibility at the starting inventory, two peaches at capacity two. At stock 3 the new row has four at capacity two, which needs only two trays. In fact the two capacity-two possibilities always differ by two peaches, so their tray counts always differ by exactly one. The matching shipment survives at the start and the crate rule now applies. The [five actual enrollments](results.json) include this neighbor and all four late vetoes. Three vetoed shapes use the aligned rule and one uses the higher-priority mass rule.

## Why two endpoint checks suffice

Keep the [original candidate order and branch elimination](../skip-ahead/design.md). For capacity k the relative counts run from lₖ to hₖ, with one count or a pair spaced k apart. The smallest stock B lies between 0 and 255−W, where W is the spread, from 1 through 6. Capacity ranges from 1 to 7. A stock N uses ⌈N/k⌉ trays and ⌈N/(2k)⌉ crates.

A common crate count c must be positive since W is positive. Base zero is impossible because some inventory would then be empty. Fix c and intersect the integer base bounds across the active capacities.

    A = max(1, maxₖ [2(c−1)k + 1 − lₖ])
    Z = min(255−W, minₖ [2ck − hₖ])

If A>Z there is no common crate count c. Otherwise every tray count on [A,Z] is either 2c−1 or 2c. Each one increases or stays fixed as B increases.

- **Odd agreement** can occur anywhere in this interval exactly when all the owners need 2c−1 trays at A. Check A ≤ minₖ [(2c−1)k − hₖ].
- **Even agreement** can occur anywhere exactly when all need 2c trays at Z. Check Z ≥ maxₖ [(2c−1)k + 1 − lₖ].

Both directions use monotonicity and the fact that there are only two possible tray counts. An agreement on trays implies agreement on crates. Visiting the relevant crate counts therefore covers every possible tray veto. This removes the separate tray-count loop. A single phase lane remains in the original front scanner. The tail still works on one arrangement and one crate count at a time. The seven capacity bounds are combinational reductions on that arrangement.

## A bill is a provisional result

One crate has the [existing three billing bands](../skip-ahead/design.md) for counts 1–5, 6–11 and 12–14. Its lowest feasible base is 1. For W up to four use that base. With W=5 only a base of 6 works, so Z must be at least 6. With W=6 no such match exists.

For larger c, the mass in grams at stock N is

    150N + 205c − 40 × [N ≤ (2c−1)k].

This is the same as 150N + 40 × trays + 125c. The heaviest one-tray difference is 40 grams and the next peach adds 150. Consequently the lightest and heaviest owners are at B and B+W. At a tied stock, the larger capacity minimizes tray weight and the smaller maximizes it. Compare their rounded-up kilogram bills at one feasible base per edge. A match ends the billing search for this arrangement. The counter still checks later crate counts for a tray veto.

The extra state is one pending flag. At the start of each crate count it says that a previous count supplied a matching bill and no veto has yet occurred. A veto terminates the arrangement immediately without emitting an address. Otherwise a new match sets the flag. On the final count an emission uses the flag or a match found on that edge. Advancing to another arrangement or sampling reset clears the flag. On a reset all scan work restarts from the saved word. No partial decision is stored.

For smallest capacity p and largest q, the next crate count is impossible if

    2cq + 1 − l_q > 2(c+1)p − h_p.

The left side grows faster because q>p. This excludes every later count. The original span bound also implies c ≤ 9. The stopping rule and the tray proof depend only on the candidate geometry. No protected word enters the public counter.

## Where the time went

| Isolated crate work | Ticks |
| --- | ---: |
| Width, mask and end transitions | 1,488 |
| Phase preparation | 54,642 |
| First crate test for each surviving arrangement | 68,816 |
| Additional crate counts | 4,093 |
| Individual billing comparisons | 3,253 |
| **Total** | **132,292** |

All earlier sections take 335,083 ticks together, including the launch edge. The public scan therefore ends at 467,375. Keep 420 private replay ticks and 43 validation and arm ticks. Ready arrives at **467,838**. Immediate request and confirmation give a reply at **467,847**.

The general reader still allocates space under its own rules. Applying the compact veto to that format would change address identities. The unchanged one-lane general control matched its original interval stream and startup records.

## Unresolved

The single-lane compact design went from 7,209 to 7,241 abstract cells in Yosys. Both isolated crate paths measured 150 abstract operations and both front paths 139. The operation mix may change actual delay. To beat the old one-lane reader in elapsed time, the new one must sustain more than 467,838 / 577,745 ≈ 80.98% of the old clock frequency. A target library and physical timing analysis are still needed.
