# Seven to Spare

[Try the clock](Seven-to-Spare.html) · [Timing checks](reports.md) · [Original storage protocol](storage.md)

## A press is clock zero

The owner approves an exact blink. One edge reserves the transaction. Four marks each need one edge to issue, one for completion and two for consecutive observations. One last edge checks the actual bank and the live ticket. That makes 18. A start at clock 25 is allowed. A start at clock 26 fails this contract.

The compact design reuses the three-bit age register from the earlier button review. The press ends that job and loads seven. It subtracts only lost progress.

| Event on this edge | Extra clocks forced |
|---|---:|
| Normal advance | 0 |
| Memory unavailable or completion pending | 1 |
| First clean observation unavailable | 1 |
| Interrupted second observation | 2 |

The last case is easy to get wrong. The clock passed and the first observation is no longer usable. Progress actually went backwards. If only one spare clock remains, losing the second read makes completion impossible, even if every later response is perfect. The writer closes the attempt as soon as that is known.

A second controller independently counts elapsed clocks and computes the minimum remaining cost after each edge. It refuses when elapsed + 1 + minimum remaining exceeds 25. A sampled equivalence proof covers program strobes, all listed owner pins, reader and writer state, expiration and effect outputs. Only the internal time representation differs.

## What can happen at the limit?

| Trace | Shared counter | Comparison |
|---|---|---|
| Seven extra waits | Start at 25 | Elapsed counter agrees |
| Eight extra waits | Expire at 22 | Unbounded start at 26 |
| Four interrupted second reads | Expire at 23 | Single-charge start at 26 |
| Four delays of four clocks each | Expire at 13 | Replenishing start at 34 |
| A 48-clock completion delay | Expire at 10 | Unbounded start at 66 |
| Seven waits and a final withdrawal | Silent | Elapsed counter agrees |

The expiry edge depends on where time is lost. A complete record can exist even when the reader expires. A previously issued operation can still finish after expiration. If power fails while the very first mark is pending, losing it leaves a blank bank. A fresh approval might then use the slot. Once a mark persists, the same clean retry stays closed.

## Why three bits of shared state suffice

Consider the same waiting command, with zero through seven extra stalled edges before the first pulse. For two delays i < j, append another 8 − j stalls and otherwise complete immediately. The shorter history still fits. The longer one misses by one. This separates all 28 pairs. An exact independent elapsed-budget decision needs at least eight temporal situations even before the first pulse, assuming no additional source of time. The core already records that much information while reviewing a card.

| Seven-cell reader | Volatile flip-flops | Logic cells A / B | Library area A / B |
|---|---:|---:|---:|
| Shared age | 52 | 701 / 663 | 975.156 / 941.906 |
| Separate elapsed clock | 57 | 721 / 719 | 1009.204 / 1022.238 |
| Unbounded in the same build context | 52 | 712 / 671 | 994.840 / 961.856 |

These matched mappings reverse source order. Sharing the counter saves five flip-flops over the independent implementation in both orders. The two unbounded context mappings differ from the prior [storage study](storage.md). Optimization and source context make small area rankings unreliable. The retained bank, physical memory drivers, clock source and optional offline observer are extra.

## Unresolved

This counts active reader edges. If that clock stops or its frequency changes, 25 ticks say little about time on the wall. A physical ceiling requires an independent time reference and an interruption path that remains effective during a stalled clock. The candidate and final output are digital samples. There is no measured frequency or electrical timing margin here.
