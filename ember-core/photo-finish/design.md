# Which clock answers first?

[Watch the finish](Photo-Finish.html) · [Comparison](README.md) · [Run evidence](reports.md)

## Hold the work constant

The [Both Ends generator](../both-ends/ends.py) assigns the same next-state calculation to two, four or eight successive edges of related clocks. A rising and falling edge of one clock provide two events. A second clock shifted by ¼ period provides four. Four clocks with successive ⅛-period offsets provide eight. In every case a single primary rising edge controls external release.

All six builds use the same ordered arithmetic per format and one read of the same guide. We mapped four new complete readers and used the two retained eight-edge netlists' reports from Both Ends. The [new two/four comparison](paired.json) aligns 48 synthetic histories per format, covering 81,984 compact and 80,688 general private steps. The [old two/eight comparison](../both-ends/replays.json) uses the same inputs. All schedule samples agree with the original owner, capacity, route, match and expected reply. The controls also exercise stale input, interrupted restart, an adverse sample at handoff, last permission withdrawal and a committed update.

For W private steps and r events per primary period, the reply occurs on tick ceil(W/r) + 11. The launch is tick one. Therefore time from launch to the first reply is **(ceil(W/r) + 10) × period**. Those ten full periods outside the private step budget matter. For example, with exactly the same time per private edge, 1,708 compact steps plus the overhead would cost 1,728, 1,748 or 1,792 such edge intervals respectively, including rounding. Packing more edges into a period makes those ten periods longer.

## Count seconds

The model uses the [same timing assumptions](../against-the-clock/design.md) and [pinned library](../against-the-clock/reports.md). Yosys and ABC produce the mapped circuits. OpenSTA includes statistical wire loads, 20 ps clock transitions and 50 ps setup and hold uncertainty. Clocks are ideal and equally spaced at one typical 1.10 V, 25 °C corner. The guide maps to logic. The pin-only comparison drops the statistical wire load.

Each ordered edge pair has a time budget of g × P, where P is the primary period and g is the positive phase separation in periods. A same-edge pair has g = 1. At trial period P and slack s, the minimum primary period for that pair is P − s/g. We take the maximum across every pair. The shortest allowed period leaves zero nominal setup slack. Each limiting path here spans adjacent edges. The table reports that path’s effective time in ns including uncertainty.

| Reader | Events | Reply tick | Path ns | Limit MHz | Estimated µs | Pin-only µs | Cells | Flip-flops |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact | 2 | 865 | 20.866 | 23.962 | 36.057 | 33.509 | 448,115 | 5,248 |
| Compact | 4 | 438 | 21.189 | 11.798 | 37.039 | 34.402 | 489,102 | 10,276 |
| Compact | 8 | 225 | 21.689 | 5.763 | 38.867 | 35.859 | 600,925 | 20,332 |
| General | 2 | 852 | 20.737 | 24.112 | 35.294 | 32.813 | 232,213 | 3,972 |
| General | 4 | 432 | 20.943 | 11.937 | 36.106 | 34.050 | 262,375 | 7,718 |
| General | 8 | 222 | 20.857 | 5.993 | 36.875 | 34.916 | 346,727 | 15,210 |

The two-edge implementation also uses the fewest cells under this mapping. That is a count of instances. Area, energy per answer and board cost are unmeasured.

## Give both designs the same deadline

The [test harness](race.py) used fresh static timing passes at two independent deadlines. One was the earlier eight-edge elapsed time. Both new clockings passed. The other was the midpoint of the two new time estimates. For each reader, divide the deadline by its elapsed periods to obtain the required clock period. This asks the circuits to finish at the same time even though their tick counts differ.

| Format | Common deadline | Two-edge setup slack | Four-phase setup slack |
| --- | ---: | ---: | ---: |
| Compact | 36.548 µs | +284.3 ps | −281.0 ps |
| General | 35.700 µs | +238.7 ps | −235.7 ps |

Positive margin means the data settles in time in this model. Both shorter-edge circuits passed the midpoint and both four-phase circuits missed it. Using the full declared constraints, a period 1% longer than each estimated minimum passed and a period 1% shorter failed setup. The minimum path and transition checks passed in those bracket runs.

## Unresolved

A design optimized for the fewest primary ticks can be the right choice for a common clock. At separate clock limits the two-edge option leads in both wire models here. The 0.8–1.0 µs lead over four phases warrants a placed-and-routed comparison including actual clock networks, process corners and a usable operating margin. No universal frequency or physical isolation claim follows.
