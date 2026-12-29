# Pin guide · Room for Ember

## What the tile knows

The public constants D9, E1 and 31 label the device design, the resident and the fixed resident revision. The on-chip four-entry policy is 24 in hex. For local inputs 00, 01, 10 and 11 it produces quiet, blink, other action and quiet. The decision has no helper input. Each transaction checks the requested labels against the baked-in values, then a specific grant, a nonzero 128-bit challenge and a fresh owner decision. All codes below are hexadecimal unless noted.

This simulation assumes independent, qualified owner and resident controls. A tester drives them all through ordinary pins. The tile has no way to recognize who is driving those pins. A lamp output is a digital indication. Sensor samples, signer verification and historical enrollment are supplied by the fixture. The storage is volatile and the 8-bit labels can be copied.

## Bus

Sample at the rising edge of clk. Start with ena high and rst_n low for a rising edge. During reset ui[0] restores A’s enrollment, 0 for original or 1 for replacement. Keep it stable around that clock. Reset or disable clears the session and both grant slots. All eight UIO pins are data inputs, with their output and enable buses tied low. Output bit 7 is the amber drive for every operation.

| Dedicated input | Role |
|---|---|
| ui[7] | Replace A and terminate the current session |
| ui[6] | Stop, including a signaled resident disconnect |
| ui[5] | Owner approval level. Low throughout setup, high at the decision and held through the desired reports |
| ui[4:3] | Two-bit resident input. Use 00 in setup and 01 for the blink proposal on the decision edge |
| ui[2:0] | Operation below |

| Op | Meaning | Payload |
|---:|---|---|
| 0 | Idle or inspect | Ignored |
| 1 | Stream | Challenge or return, 16 bytes most significant first |
| 2 | Return metadata | Two spare bits, two verified signer bits, two source bits and two reported-target bits |
| 3 | Apply | Zero to arm. For a report, bits 4:0 observation, bit 6 historical record valid, bit 7 enrollment at issue |
| 4 | Enrollment and permission | Exactly four writes in order. D9, E1, 31, then B5 or B6 for slot one, B9 or BA for slot two. Low pair 01 names A and 10 names B |
| 5 | Decision or explicit second turn | Decision ignores payload. A second turn requires 52, released approval, quiet cue, both first receipts recorded and slot one sealed |
| 6 | Inspect | Low nibble selects a readout |
| 7 | Draft | Latch an arbitrary helper byte. Only the draft readout changes |

Use clocked inputs. Changing ui[6], ui[7] or losing approval during the live decision can suppress the drive combinationally. One sampled veto latches the halted condition through the session. A momentary pulse between edges can be missed. There is no synchronizer or debounce model. A rejected or cancelled session needs reset. Writes already underway can retire a grant without a blink.

## Try a whole turn

1. After reset, issue four writes using control 04 and data D9, E1, 31, B5. Send 16 nonzero-challenge bytes with control 01. Arm with 03/00. Check 06/09 for 53. The final 53 is a status byte.
2. Present 2D/00 at tick 0. Keep 20/00 through tick 9. On a clean first grant the two high samples are ticks 5 and 6. Change tick 5 to 00/00 for a last-edge withdrawal. Keep every other sample unchanged.
3. On a fresh successful trial, send the same 16 bytes with control 21 at ticks 10–25. Write 22/55 for original A at 26, idle 20/00 at 27, then 23/09 at 28. A 03/09 on that last edge withdraws instead of accepting. A mismatch leaves the slot free for a complete retry.
4. Idle at 29. Send the same 16 bytes with control 21 at 30–45. Write 22/79 at 46 for quiet B observing A, idle at 47, then 23/00 at 48. Read 20/00 for 0F. A quiet 00 is a saved observation only when the B presence bit is set.
5. For a second turn, issue 05/52 with approval released. Run step 1 again with B9 or BA and a fresh challenge. The first turn’s lamp reports clear, its grant marks remain. There is no third grant without reset.

Signer code 1 means original A, 2 replacement A, 3 B and 0 unknown. Metadata 65 represents replacement A reporting on A. For target B, the report nibble names B as target and the expected observations are A quiet and B lit. The fixture must verify each exact report and keep challenges fresh across all relevant resets.

## Outputs

With operation 0 the low seven bits from high to low are halted, new A enrollment, receipt window open, complete, confirmed, B present, A present. With operation 3 they are open, complete, confirmed, historical match, live source match, enrollment change and accepted. Operation 7 reads the low seven bits of the draft.

Operation 6 selects the following with the data nibble. 1, 2, 3 and 5 show the low seven bits of D9, E1, 31 and 24. Selector 4 returns their high bits in that order in the low nibble. Selector 6 shows three state bits and four grant marks. Selector 7 shows halt, live and the five-bit byte count. Selector 8 reports drive acknowledgment, writing, current A and controller phase. Selector 9 shows state, second slot, target and ready. A and B show presence mask and five-bit report. C reads Apply status. D and E show the low seven and high one draft bit.

States 0 through 7 are device, resident, revision, grant, load, ready, live and halt. Reaching complete only says both reports arrived. Confirmation further checks that the requested lamp reported a pulse and the other reported quiet.

## External hardware

No physical device is required. This is a local research kit. The simulated lamp and the ordinary input pins are unsuitable as standalone evidence of an actual lamp, a human decision or a running model.
