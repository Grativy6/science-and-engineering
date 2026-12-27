# How to keep every safe answer

[Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/every-safe-answer/Every-Safe-Answer.html) · [Owner guide](README.md) · [Results](results.json)

## What counts as the same behavior

Keep the [previous contract](../the-same-listener/design.md). An audience has a compatible set of inventories. The true owner knows stock n and tray capacity k. Every approved query must give precisely the same word or the same “Held” as before. Each proposed public movement of ±1, ±2 or ±3 must have the same accept or hold result. The private owner must recover the same n and k. A discarded distinction must stay irrelevant after any finite sequence of these operations. Permissions, caller binding, active firmware and proof of a complete history remain separate trusted inputs.

Let b be the least possible count and W the largest minus the least. There are at least two counts, so 1 ≤ W ≤ 255. Subtract b from every count. Each capacity has either an empty row or a pair of relative endpoints. The old flag R indicates whether, within every occupied row, all possible counts have the same remainder modulo that capacity. A movement leaves these relative rows and R unchanged. Only b and actual stock n change. The feasible positions are 0 through 255 − W inclusive. All can be reached using unit steps.

## Direct record · 56 bits

The [compiler](compact.py) tests four representations in a fixed order based on the common profile. It never consults the true member to choose a representation. The first 19 bits always store b (8), n (8) and k (3). Capacity zero is reserved. The remaining 37 bits encode a profile. A successful movement adds 257 times the signed amount to the word. Both byte fields stay in range, so no carry or borrow crosses their boundaries. A held move changes nothing.

### 1. Narrow ranges

If W ≤ 6, each capacity row contains two ordered numbers between 0 and 6 or is empty. There are 28 ordered pairs with lower ≤ upper. Encode (l,h) by h(h+1)/2 + l and use 28 for empty. Seven 5-bit fields, R and a tag consume 37 bits. The original endpoints are recovered exactly.

### 2. A common tray answer somewhere

For a wider profile, search the legal positions for any common tray count t. At that position every occupied capacity k has all its counts inside one tray interval ending at kt. The extreme spare counts belong to 0…k−1. Encode their ordered pair with the triangular index above, plus one, reserving zero for empty. The seven fields need 1, 2, 3, 4, 4, 5 and 5 bits. Alongside t they occupy 32 payload bits. Subtracting the spare endpoints from kt restores the counts in reverse order. Subtract the smallest restored count and add b. Within one tray interval a common remainder is possible precisely when each row is a singleton, so R is recoverable.

### 3. A common mass somewhere

For each fixed k, the tray-inclusive mass g = 150n + 40⌈n/k⌉ strictly increases with stock. Agreement pins one count per occupied capacity. Given g and k, recover t = ⌈g/(150k + 40)⌉, then n = (g − 40t)/150. This holds because the mass at the end of tray t is t(150k + 40), and every positive count using that tray exceeds the end mass of tray t−1. Zero works directly. A 16-bit mass and seven occupancy bits suffice. Normalize again and add b. The common-remainder flag is true.

### 4. Wide ranges with neither agreement

Now W ≥ 7 and no possible position has a unanimous tray or mass answer. Full packing includes tray count. The crate answer also determines it, since trays equal twice the number of crates minus the free tray slots. Both therefore stay held.

Could dispatch still agree? If the crate counts differ, no. If the crate counts coincide, the extreme inventories differ by at most one tray. Their gross masses then differ by at least 150W − 40 ≥ 1,010 grams. Two such masses cannot have the same rounded-up kilogram bill. This leaves only the capacity and spare-place tests.

Store W, R and a three-bit relative remainder per row, with 7 for absent. The software directly computes the remaining answers. The [circuit](reader56.sv) feeds the old reader a conservative superset. When R holds, include each row’s first and last relative values with that remainder between 0 and W. Otherwise expand each active row to 0…W and keep R false. The original extremes remain, so movement limits match. An already disagreeing query cannot become unanimous by adding possibilities. The capacity and spare-place results are unchanged. Thus the synthetic wider rows are sufficient even where the exact history could not be reconstructed.

### Wire layout and closure

| Selector | Bits above the common private fields |
| --- | --- |
| Narrow | Bit 19 set, row indices in 20…54, R at 55 |
| Tray | Bits 21…19 = 010, tray count in 22…29, row codes in 30…53 |
| Mass | Bits 21…19 = 100, grams in 22…37, occupancy in 38…44 |
| Remainders | Bits 21…19 = 000, width in 22…29, row remainders in 30…50, R at 51 |

The three wide selectors are written most significant bit first. Unused high bits are zero. Bit 19 alone selects the narrow mode. Decoding restores equal bounds, equal answers, and equal owner values. A move translates each representation by exactly the same public amount or is held by both. Induction covers all later requests for any valid profile under these formulas. A changed recipe requires a new argument.

## Catalog · why exactly 24 bits for the finite families

The [compiler](catalog.py) regenerates all 4,117 fixed and 110,893 two-date observation sets. These give 25,644 distinct normalized profiles. For every profile write down the **complete sequence** of seven public replies at each of its 256 − W legal base positions. Use 16 bits per reply, with 65,535 for the distinct hold code. The largest real packing value is 65,280. Group by full byte-string equality. Hashes are only provenance checks.

This produces 13,516 distinct curves. For a curve C let S(C) contain the union of distinct owner slots (n−b,k) across its source profiles. Each slot can visit every base position. A complete class of persistent states is described by (C, owner slot, b). The number of classes is

**Σ over C of (256 − W(C)) × |S(C)| = 15,907,911.**

**Sufficiency.** Store a consecutive block of IDs for each curve, then one consecutive interval of length 256 − W per slot. Positions within the interval are numbered by b. Each slot points to one original normalized profile that actually contains that slot. Its answers match the entire curve. This detail matters because two profiles with identical replies need not contain the same owner inventory. A move can use ID + amount only after the earlier guard has accepted the movement. The offset never crosses an interval boundary.

**Necessity.** Differences in true count or capacity are observable to the authorized owner. Different b values can be distinguished by repeated withdrawals of one until one reader holds. Different widths at the same b are distinguished by repeated additions. With both b and width equal, a difference in the future curves gives a reachable position and a question that distinguish them. Move there by unit steps and ask. If those tests all agree, the owner slot agrees too. Thus distinct classes cannot share a persistent code in a deterministic self-contained reader that must restore the owner and support those operations. There is no external per-audience history to consult. The common fixed ROM is allowed.

23 bits give only 8,388,608 codes. 24 bits give 16,777,216, enough for the entire family and a zero handoff sentinel. This is a lower bound for this interface and domain. It says nothing about encoding only public decisions, giving up owner recovery, restricting future movements, or retaining per-audience state elsewhere.

### Shared memory and clock behavior

| Stored component | Entries | Bytes per entry | Total bytes |
| --- | ---: | ---: | ---: |
| Sorted curve directory | 13,516 | 7 | 94,612 |
| Owner slots and representative indices | 166,585 | 4 | 666,340 |
| Normalized profiles | 25,644 | 15 | 384,660 |
| **Total** | | | **1,145,612** |

[The adapter](reader24.sv) accepts a trusted ID at load. It uses 14 padded directory probes, one slot read and one shape read. After those 16 ticks the old controller can rearm. Ordinary moves retain the same slot. After a cut the adapter repeats the lookup from the durable ID. Its internal addresses and decoded owner record must remain private. The three bytes count only the retained per-audience word. The storage tie with the direct form is 286,403 records for this ROM layout under ideal byte packing, ignoring all other costs.

The catalog has no general coverage claim for arbitrary unions of partially observed histories. [The owner importer](repack.py) checks the shape and **every compatible slot** before selecting a format. If even one slot is missing, use the direct representation for the whole audience. The decision must not depend on the actual secret member. In a population mixing formats, a trusted format selector or fixed partition is required. It is outside the individual word counts.

## Limits

Both simulated adapters rely on canonical inputs, immutable policy and catalog versions, exclusive ownership, trusted grants, anti-rollback storage and atomic retention. The hardware used to supply those properties has not been costed. The adapters expand to wider internal signals and use the previous reader. The 56-bit decoder needs arithmetic. The 24-bit decoder spends memory and startup time. Neither result proves lower total chip area, energy savings or resistance to internal timing, power or address observation.
