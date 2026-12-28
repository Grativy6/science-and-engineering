# Both Edges · PECAN below 1,024 rising ticks

[**Open the offline bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/both-edges/Both-Edges.html) · [Arithmetic and clocking](design.md) · [Measured results](results.json) · [Map](MAP.md)

The two-edge implementation meets the target in clock periods. The rising-only build misses it. Both still need more than 1,024 individual work steps. All four main builds use one phase lane, the original sixteen routes and exactly the same **192 read-only bytes per reader** as [Pocket Guide](../pocket-guide/README.md).

## Measured schedules

The launch rise counts as tick 1. The table counts private state transitions separately from the public rising edge on which the first approved reply appears. An immediate request and continuous permission are assumed.

| Reader | Private clock | Private rises | Private falls | Private steps | Ready tick | Reply tick | Full periods elapsed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact | Rising | 2,018 | 0 | 2,018 | 2,020 | 2,029 | 2,028 |
| Compact | Both | 1,009 | 1,009 | 2,018 | 1,011 | **1,020** | 1,019 |
| General | Rising | 1,929 | 0 | 1,929 | 1,931 | 1,940 | 1,939 |
| General | Both | 965 | 964 | 1,929 | 967 | **976** | 975 |

After private work, eleven more rising-edge steps cover the registered handoff, arming and nine steps to the reply. That gives 2,029 compact and 1,940 general logical steps in either clocking mode, excluding idle edges. The two-edge design spends additional temporary storage to execute private steps twice per period.

## Try it

1. Select **Compact** and **Old · 33 steps**. The two-edge reply misses by four ticks. Switch to **New · 17 steps** to see it beat the target by four.
2. In **Watch the handoff**, compare the last private step on the compact falling edge with the general rising edge. The release side always waits for a fresh rise to capture the result.
3. Choose **Half speed**. The fewer periods no longer win in elapsed time at that frequency ratio. The two clocks are hypothetical.

## Replay

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) with adjacent labs intact. Run from this directory. The first check uses Python 3.11 or newer. The second compiles the circuits on Linux with make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes.

~~~sh
python3 -B verify_edges.py
python3 -B verify_edges.py --clock
~~~

The full run compares all eight experiments against the stored results using the public Pocket Guide and Sixteen Doors fixtures. The trace check uses temporary files and compares each logical step. The viewer’s frequency slider is a hypothetical calculation.

For an RTL export, run `python3 -B edges.py 32 dual FRESH_FOLDER`. Select 33 for general and single for the rising-only configuration. Set first_light BITS to match.

## Unresolved

The added storage is substantial. The flattened Yosys builds use 2,751 versus 13,344 temporary register bits for compact and 2,114 versus 6,689 for general. The 192-byte budget covers only the guide. Half-cycle timing, physical reset behavior, area, power and leakage are open. A reader that finishes in fewer than 1,024 individual transitions is also open.
