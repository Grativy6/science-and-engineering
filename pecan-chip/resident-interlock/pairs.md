# The Next Read

[Try the recorded changes](The-Next-Read.html) · [Proof and run record](reports.md) · [One Idle Tick](banks.md)

## Watch the first use

The engine's first pair is written at tick 1,434. Both words read back correctly at 1,435. At 1,436 the diagnostic changes hidden state from 0 to 1. The original test released the fixed question after a human press. The revised receiver catches the mismatch at **1,845,111**, when the second layer consumes that row. On the next sampled tick the writer is held in reset. No proposal, no vote, no spend.

The new circuit keeps one extra bit alongside each hidden and cell pair. A read checks whether the number of ones in both values still has the same parity. The hidden and cell ports are already there. When the calculation needs only one side, the other port selects the same row and bank. The check also runs during the write verification clock. An old inactive bank can contain unrelated bits. It cannot veto this run merely by being present.

A legitimate full question requires 59,343,456 hidden consumptions, 29,904 previous-cell consumptions and 32,396 pair readbacks in this fixture. At each of those 59,405,756 samples the memory supplies both halves. Extra read activity, fanout, access time and power matter even when the control schedule gains no cycles.

## Now change the failure

| Actual diagnostic change | Shared bit | One bit per half |
|---|---|---|
| Quiet input, hidden 0 to 1 at the next clock | Stopped | No joined run |
| Quiet input, hidden 0 to 0.5 | Full question | No joined run |
| Quiet input, hidden 0 to 1 plus a cell sign flip | Full question | Stopped |
| Active input, one bit changed in each half | Only STOP | Stopped |
| Active input, two bits changed in hidden only | Only STOP | Only STOP |
| Hidden 0 to 1 and the stored parity also changed | Full question | No joined run |

“Only STOP” means the writer completed without the requested question. “Stopped” means a hardware veto. Those outcomes look alike from outside but give different evidence to the owner. A change involving the companion can also stop a turn when the selected arithmetic operand is unchanged.

**Across words** shows a particularly revealing pair. Positive zero becomes 1 in the hidden half, a seven-bit change in binary32. Positive zero becomes negative zero in the companion, one more change. Eight changes preserve the combined bit. Both separate checks fail on their odd counts. **Same one word** then defeats both arrangements with just two changes inside the hidden word.

In the mismatched histories that still generated all 13 pieces, the exact IDs, token clocks and recorded owner reviews agreed with the fresh control. The detector could see no distinction in that stream. No press left the grant open. A press followed by a last veto spent the grant without releasing the card. An uninterrupted owner approval released it. The failure is an incorrect proposal, not an automatic action without an owner.

## What it costs

The two banks store 4,984 pairs of 64 bits, or 39,872 bytes. Packed storage is shown independent of any particular SRAM layout. Logic blocks were separately mapped with two source orders and the existing research library.

| Component | Extra packed storage | Mapped cells A / B | Library area A / B |
|---|---:|---:|---:|
| Read steering and conflict check | None | 95 / 94 | 130.872 / 130.074 |
| Combined checker, one bit per pair | 623 bytes | 130 / 130 | 204.820 / 204.820 |
| Separate checks, one bit per word | 1,246 bytes | 129 / 129 | 203.490 / 203.490 |

These logic counts exclude the check array, existing state memory, readback mechanism, added activity and connection to the final fault gate. They are not integrated die areas. Separate parity buys narrower identification and catches some cross-word changes for twice the packed storage. It is no guarantee against an even change in one word.

## What the proofs say

The clocked induction tracks an arbitrary physical slot through the actual controller's row addressing. Every active use selects matching hidden, cell and mark locations. The slot was written during the current step or the appropriate immediately previous step. A cold reset discards that history. The argument uses symbolic data and valid non-trapping execution. The read path remains digital and assumes honest addresses and write observations.

The combinational checks allow arbitrary original data and independently selected changes in stored data and check bits. Every single changed bit in a watched codeword is detected. Two distinct changes within one parity group cancel. With split checks a change in each group is detected. The full-clock simulations above test a selection of consequences, including a corrupted mark by itself and a corrupted mark paired with changed data.

## Unresolved

Changing a value and its evidence together can defeat local error detection. Even a fully consistent request cannot establish who loaded the prompt, where the memory port is routed or whether the speaker approved the action. Compare the benefit of strengthening storage checks with the benefit of independent, local approval evidence. Both should be measured against the same wrong proposals. Timing, activity and the physical form of the memory remain open.
