# Quarter Turn · sharing the time between two sequential jobs

[Interactive lab](Quarter-Turn.html) · [Measured schedules](README.md) · [Run records](results.json) · [Reproduction](README.md#replay)

## The shortcut

The old [Both Edges](../both-edges/design.md) reader reserved enough time for the longest scan, waited for that deadline and then reserved enough for the longest replay. [Pocket Guide](../pocket-guide/design.md) already puts each saved word in exactly one of three consecutive sections of one route. It takes one lane to scan that section and then to recover the owner.

Let S(j) count the arithmetic edges of section j. Let R(j) be the largest number of replay edges needed by any member of that same section. A sufficient common budget for all legal members is

**B = max over j of [S(j) + R(j)].**

For any word in j the scan cost is S(j) and the subsequent private match needs at most R(j). Taking the maximum of their sum is enough. This bound does not assume independence between the two costs. No extra per-section values enter the circuit. The guide retains the same two markers per route and the new timer uses one constant per build.

The [profile](profile.py) walks each original interval in order. For ordinary replay, a packet's latest candidate is the largest occupied member index plus one. Direct owners have a one-step allowance. For spare packets the waveform includes the width decisions before the phase. The checker reconstructs each width band from its minimum capacity, period and width. It sums the twelve-event decisions in tall columns or the diagonal bisection costs for shorter ones, then adds the zero-based phase plus one. The same arithmetic is checked by the [old width tests](../sixteen-doors/widths.py). The profiler includes reserved positions.

| Reader | Earlier scan + replay allowances | Shared budget | Steps saved |
| --- | ---: | ---: | ---: |
| Compact | 1,259 + 729 = 1,988 | **1,852** | 136 |
| General | 1,110 + 786 = 1,896 | **1,833** | 63 |

Compact door F section 2 takes 1,259 scan edges but needs only one recovery step. The maximum shifts to two other places.

| Reader | Door | Section | Saved word | Scan | Recovery |
| --- | --- | ---: | ---: | ---: | ---: |
| Compact | 3 | 2 | 1,387,229,714 | 1,134 | 718 |
| Compact | E | 1 | 4,193,014,975 | 1,131 | 721 |
| General | 2 | 1 | 2,660,866,697 | 1,110 | 723 |

All three are actual legal positions. With the full budget they recover an owner, evaluate the approved tray question and answer HOLD. Removing one private event from the timer leaves each without its owner, so no response is emitted. This pins the shortest common scan/recovery allowance for this fixed partition, order, unranker and timing convention. The one-step cut need not change the subsequent primary capture number. An incomplete calculation can fail within the same external period.

## Hiding the changeover

The [scheduler](quarter.py) moves from SEARCH into REPLAY as soon as the selected work finishes and the guide has drained. The scan must have found the packet and reached the expected address total. The two phases never run simultaneously. A route that fails to drain is marked bad at the common deadline, then follows the same validation schedule. A matched leaf becomes the private winner. Any spare time is still monitored for loss of binding, stop and substitution of the saved word. The outward stage code combines the two private phases. The raw match and packet history remain private.

The other costs are fixed. One guide launch, two skips, one section end and one scan-to-replay transfer add five private transitions. Division takes 17. The final owner selection and latch take eight. General also needs three unpacking steps. Thus private work is B + 30 for compact and B + 33 for general. These scheduled state transitions include any remaining wait and control time. They are not counts of physical gate switches.

## Four phases versus two edges

In the two-edge design the private state advances on I↑ and I↓. In the four-phase design the order is **I↑, Q↑, I↓, Q↓**. Q is a second clock delayed by a quarter of I's period. There is no faster clock generated inside the design. The two input waveforms and their phase relationship are external assumptions.

The [bank generator](banks.py) keeps one next-state function. For each logical register, the live value is the XOR of two or four physical banks. At an edge, one bank captures the desired next state XOR the other banks' values. The held values cancel when read back. Only the bank assigned to that edge changes. The first primary rise primes the other banks. Guide read, result capture, permission and release stay on the primary rising edge. Stop, word changes and binding loss are also sampled across the private handoff, including both edges of Q. The clocked controls check each reset release position.

Let W be private steps and r be two or four events per primary period. The raw owner result occurs on event W. The first eligible primary rise to register it is ceil(W/r) + 1. Neutral arming needs one more rise and the immediate permitted reply takes nine more. Launch counts as tick one.

| Schedule | Compact work | Two-edge reply | Four-phase reply | General work | Two-edge reply | Four-phase reply |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Separate deadlines | 2,018 | 1,020 | 516 | 1,929 | 976 | 494 |
| Shared deadline | 1,882 | 952 | **482** | 1,866 | 944 | **478** |

An approved reply before rise 512 allows 500 primary periods of private work, hence at most 1,000 two-edge or 2,000 four-phase updates. Keeping today's guide and scan order, the longest scan alone already needs 1,259 or 1,110 steps. Even an ideal division of the busiest route into three parts needs at least 1,099 or 1,037 steps under the same work assumption. See [the earlier lower bound](../both-edges/bounds.py). A two-edge success requires a change to the scan work or the assumptions.

## The delayed-clock control

On one legal three-tray word per format the [driver](late.cpp) suppresses complete initial Q cycles while the primary clock continues. Missing m cycles costs two private opportunities each. While Q joins before work finishes, the predicted reply is ceil((W+2m)/4) + 11. Compact crosses from 511 to 512 at 59 to 60 missing cycles. General crosses at 67 to 68. With Q held low throughout, replies return to 952 and 944. No clock edges overlap in these tests. They do not establish tolerance of arbitrary skew or malformed pulses.

## Physical cost and limits

| Configuration | Temporary register bits | Abstract cells after mapping |
| --- | ---: | ---: |
| Compact, two edges | 13,344 | 10,441 |
| Compact, four phases | 26,464 | 11,415 |
| General, two edges | 6,689 | 7,427 |
| General, four phases | 13,151 | 8,170 |

The [structural check](structure.py) compares the same 16 × 96 ROM initialization in all builds against Pocket Guide. Its 192 bytes are separate from the temporary register counts. Generic logic cells vary in width and are not a placed area estimate.

Between the launch and reply rises there are 481 versus 951 elapsed periods compact and 477 versus 943 general. A real four-phase implementation must therefore sustain more than 481/951 or 477/943 of the respective two-edge primary frequency to win on elapsed time, about 50.58%. Each private step now has roughly a quarter period to settle. Extra state and XOR logic can change the critical path.

## Unresolved

The experiment assumes stable protected storage and well-behaved clock edges. It does not establish physical phase integrity, attainable frequency, reset safety in silicon, energy, isolation against physical observations, or an optimum across other encodings.
