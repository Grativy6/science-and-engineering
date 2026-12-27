# The Fork · one lane and one compiled boundary

[Try the timing controls](The-Fork.html) · [Assembly](lane.py) · [Measurements](results.json)

The timer limit is 2¹⁵ = 32,768. It is one bit smaller than the previous target. The old compact and general records still occupy 32 and 33 bits respectively. The change is in the reader, so earlier saved words need no migration.

## 1. Put one boundary in the format

The earlier generator lists basic, mass, aligned and spare rules before all wide trays, narrow trays and crates. Let C be one plus the total address extent of those first six rules. [The format calculator](divide.py) derives C with integer arithmetic from the existing domain. It consumes no user records, measurement files or experimental timings. One build uses one scalar C. This deliberately moves a small amount of work to assembly time.

| Position count | Compact | General |
| --- | ---: | ---: |
| Three basic rules | 59,404,800 | 59,404,800 |
| Common mass | 110,076 | 28,901,376 |
| Aligned | 309,845,586 | 500,747,776 |
| Spare | 3,341,834,222 | 4,547,463,040 |
| **First upper ID, C** | **3,711,194,685** | **5,136,516,993** |
| Final allocated position | 4,201,456,087 | 7,433,170,327 |

At launch take the lower branch for IDs below C. Start its cursor at 1 and require it to end at C. For the upper branch, start at C and require the original exclusive end. The first upper ID is determined by the extent of the address space, including reserved holes. It need not represent an owner.

**Why old words keep their meaning.** If the original intervals have lengths dᵢ, interval i begins at 1 + Σ dⱼ over all j<i. For an upper interval, substitution of C for the omitted prefix gives the same sum. Every match therefore has the original relative offset. Both routes keep the original order within each group. The stored word is sampled at launch and monitored through validation. A change followed by a restoration still fails the load.

The bit selecting the route is private. There is no second search in parallel. The [timer](budget.sv) sees start, clock and reset. The internal walker additionally sees the upper/lower decision. Its state machine enables at most one of the existing front, tray and crate engines on each edge. The 7,424-edge private expansion follows that search. Yosys found no addressable lookup memory. The scalar threshold is a real format constant and must be regenerated and checked if any of the earlier address rules change.

## 2. Fit each route into its time slot

A split alone leaves the compact upper route at 28,249 edges and general at 37,684, before recovery and arming. Each needs further work.

**Compact lower.** [The front changes](left.py) keep the alignment logic from [Mirror Harvest](../mirror-harvest/design.md). For spare entries use actual column height as in [Sunflower Step](../sunflower-step/design.md), still splitting the compact band at width six when the seven rule applies. This removes 1,655 public search edges. Private expansion uses quotient and remainder for spare packets and the old shift and mask for aligned packets.

**Compact upper.** The wide tray calculation uses the freshly computed bounds on the first range edge. If a full run cannot be grouped immediately, the next tick starts one tray later. This removes 2,083 edges. For invoice tests, evaluate the first possible base immediately on the bounds edge, then try subsequent bases only if needed. This removes 1,087 more. The pending witness and late veto described in [The Last Crate](../the-last-crate/design.md) are unchanged. All four historical vetoes still occur.

**General upper.** The two narrow axes have the same ordered path list. For a fixed width W and capacity difference d, write n(A) for the number of offsets on a lower path A. It is one when the first increment is zero and d−a₁+1 otherwise. With N=Σ n(A), the original general layout gives the whole group for A an extent

    n(A) × N × (W+1) × (d+1) × (256−W).

[The first pass](right.py) sums offset counts, and the second emits one group per lower path. The earlier subset decoder restores the upper path, x and y in order. The compact repeated-slope exclusion does not apply here. Preserve every reserved position. For these narrow entries the x,y choice is already complete when the old unpacker receives the leaf, so only wide entries need its additional coordinate arithmetic. This reduces narrow work from 15,522 to 2,179 edges.

## 3. The deadline and the negative control

| Rising edges after reset | Compact | General |
| --- | ---: | ---: |
| Lower route, active | 24,922 | 19,660 |
| Upper route, active | 25,079 | 24,341 |
| Lower route, waiting | 157 | 4,681 |
| Upper route, waiting | 0 | 0 |
| Launch plus longer route | 25,080 | 24,342 |
| Private replay | 7,424 | 7,424 |
| Final arithmetic and arming | 43 | 46 |
| **Ready** | **32,547** | **31,812** |
| First immediately authorized reply | 32,556 | 31,821 |

The two active lengths are alternatives. Neither route stops at a private match. The timer expires on the same edge for every word in that build. At expiry the reader requires that the private walker finished, the cursor agrees with its endpoint, and exactly one packet matched. Bad loads cannot arm.

In [a deliberately shortened build](early.py) the timer expires one tick earlier. In both formats a valid upper address had already matched, and the expected final cursor was already present. The scanner still had an unfinished transition. The upper route was refused, with no strobe. The shorter route retained enough padding and armed. This is a test of the completion guard. It does not prove a global timing minimum.

## 4. Where the information goes

The previous readers traversed the same arithmetic sequence for every word of one format. The new design replaces that stronger internal property with a fixed outward schedule. Its private route reveals which side holds the record. Even the time at which that route starts waiting distinguishes the two sides. The normal top reports only the coarse decoder stage on the supervisor section output. The branch and true search section are private. The old match and owner debug pins and the memory payload still require a protected enclosure.

The [paired experiment](pairs.py) drives identical controls through two separately instantiated readers. For the compact cross-route pair, private words 192,554,432 and 3,912,190,872 match at ticks 3,461 and 1,461. The general pair uses 293,320,210 and 5,843,149,364 and matches at ticks 1,050 and 1,266. The schedule includes a reset during the scan, one during replay, a veto, a committed update and restart. Recipients saw three trays, Hold, three trays, Hold in both runs.

No difference appeared in the compared public or supervisor signals in these finite trials. The private path probes did differ. A design with visible branch selection, memory addresses, power or internal timing would need a different analysis. When even internal branch choice must be independent of the word, retain the earlier readers.

## Unresolved

Compact grew from 10,015 to 10,064 abstract operations and general from 7,086 to 7,281. These are lowered operations, not equivalent gate areas. Both pass the timer target in clocked simulation under stable memory and neutral startup conditions. The longer combinational paths and the protected route still need physical evaluation.
