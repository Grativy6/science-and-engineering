# Opposite Day

[Play the comparison](Opposite-Day.html) · [Say No First](pilot.md) · [Verification record](reports.md#opposite-day) · [Bench](Bench.html)

Can PECAN send opposite levels over two wires and catch a stuck value on either one, even on the very last tick?

**A single stuck wire cannot turn a settled stop into approval.** A pin stuck at its correct value can remain invisible on that tick. These are two different promises. We can keep the first one while we wait to test the second.

## Same reading, two stories

Choose **Last tick**. The panel withdraws at 46 and sends 01. A sticks high at the same simulated edge. The receiver sees 11, refuses and records the mismatch. The next test asks A to go low at 46.25. A misses.

Choose **Same 11**. This time the panel continues to agree and sends 10. B sticks high. The receiver sees exactly the same pair through tick 46. It refuses again. At 46.25 the line correctly returns 01. At 46.50 the panel sends 10, and B stays high. Now PECAN knows which input missed its test.

Choose **Hidden fault**. A sticks high while the panel sends 10. The received 10 and the entire earlier history are consistent with a healthy approval. The lamp starts with valid permission. The next test exposes A. **Freeze link** removes that next test. No memory of the earlier readings can identify a change that never appeared in them.

## The last sample

Read A first and B second. At the decision, only 10 can let the existing reader proceed. The local identity, grant, display, button, owner and last veto keep their previous jobs. These examples assume a valid earlier history, a fresh fault on the last edge and running probe clocks afterward.

| Fault at 46 | Real stop 01 arrives as | Real approval 10 arrives as | First failed probe |
|---|---|---|---|
| None | 01 · stop | 10 · continue | None |
| A stuck low | 01 · stop | 00 · reject | A at 46.50 |
| A stuck high | 11 · reject | 10 · continue | A at 46.25 |
| B stuck low | 00 · reject | 10 · continue | B at 46.25 |
| B stuck high | 01 · stop | 11 · reject | B at 46.50 |

A stop and a permission differ in both positions. Altering at most one position leaves either the original word or an equal pair. The receiver blocks both 00 and 11. It cannot infer the intended word from an equal pair. Even if the answer was probably yes, it must decline.

The [circuit](rails_link.sv) holds a mismatch until reset. Two known test pairs, 01 then 10, precede each decision. The next beat gives the data time to settle. Only the fourth is a decision. Test symbols never constitute permission. A discrepancy during a known test marks each pin that failed. An equal pair at a decision sets the general alarm without blaming either pin. The first failed test may come later and separate the possibilities.

The data comparison guards the current release directly. The **old alarm** control checks A and consults the previous alarm register. At 46 its register can record a new disagreement on the very edge on which it permits the wrong blink. The **plain pair** omits the test symbols. It can refuse every settled single-wire corruption here, but it cannot name the failed pin from a known probe.

## What the runs established

| Reader | Missed direct stops / 168 | Single faults located by probes / 400 | Flip-flops | Cells, two orders | Library area |
|---|---:|---:|---:|---:|---:|
| Live pair | 0 | 400 | 103 | 1,114 / 1,081 | 1659.308 / 1625.526 |
| Old alarm | 30 | 400 | 103 | 1,160 / 1,116 | 1720.222 / 1664.628 |
| Plain pair | 0 | No probes | 96 | 1,091 / 1,087 | 1602.118 / 1594.670 |

The 168 direct stops cover both recipients, four single-wire faults and 21 arrival times through the final decision inclusive. At the exact last tick, eight of the sixteen fault cases over both panel choices and recipients changed the sampled level. All eight raised an alarm immediately. The other eight looked ordinary. Each of the sixteen persistent faults missed a named probe by 46.50 when clocks continued. The separate one-sample glitch was rejected but disappeared before a probe could identify a pin.

The full pair adds one flip-flop to the 102 in the earlier coded reader and needs a second data conductor. Plain checking adds one flip-flop to the 95 in the earlier steady reader. Two phase bits in each endpoint plus a startup flag, a sticky alarm and two diagnostic flags account for the eight additional registers in the full version. A clean press at 26.5 still votes at 28 and blinks at 46 with four grant marks. No new reader tick was required. The mapped digital estimates omit clock generation, line drivers, wiring, bias, storage technology and physical timing. Both paths need to be real at the receiver. Inverting one received wire locally would turn every faulty value back into a plausible pair.

## When the good wire is late

Choose **Slow B**. A sticks high. The panel sends 01 in time for A, but the remaining working wire B still carries the zero from 10. The pins now read a perfectly plausible 10. The blink starts. Move the stop back to 45.85 and B has time to bring the veto through. Delaying A and holding B low gives the opposite example.

The travel sweep uses 0 or 0.125 tick of delay independently on each wire. The input grid is 0.05 tick. A direct change precedes the sample in the same labeled slot. For the delayed path, three slots are enough and two are too few in this fixture. Of 224 single-fault travel runs with a stop no later than tick 46, all 152 with both underlying signals settled blocked the blink. In the other 72 runs there were 24 starts. The counts describe only this grid of chosen times.

## Unresolved

Two faults that present 10 together and a false approval before the encoder both passed the last check. The extra wire gives evidence about the connection under the stated single-fault model. It cannot establish whether the panel itself is truthful. Probes need power and aligned running clocks. Physical skew, coupling, thresholds, metastability and setup time remain unmeasured. All hardware here was simulated.
