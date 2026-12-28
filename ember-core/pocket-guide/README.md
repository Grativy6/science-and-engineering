# Pocket Guide · 192 bytes per reader

[**Try the offline bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/pocket-guide/Pocket-Guide.html) · [Circuit and accounting](design.md) · [Results](results.json) · [Map](MAP.md)

Both compiled readers meet the strict **2,048-tick** goal on one phase lane and exactly the sixteen original address routes. Each one reads a 12-byte row once at launch. Two marks let it count past work that cannot contain the saved word. The first permitted response arrives before the deadline in both formats.

| Reader | [Sixteen Doors](../sixteen-doors/README.md) first reply | Ready | First reply | Distance to 2,048 |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32-bit saved word | 4,079 | **2,035** | **2,044** | 4 ticks |
| General · 33-bit saved word | 3,953 | **1,946** | **1,955** | 93 ticks |

The build assumes stable protected storage, neutral startup controls and a permitted request on the next edge after arming. Timing starts at the first rising edge after reset release. An extra four ticks in the compact reply would reach 2,048 and fail the strict goal.

## Try it

- On **compact F**, select the three example IDs. They use 1,159, 1,259 and 879 arithmetic edges. Switch to **Listener** to see the fixed outward schedule.
- In **A dozen bytes for each door**, flip any bit in the selected row. The viewer decodes the parity groups and replays the measured refusal. Restore the clean row.
- Compare one through four markers. Two per door is the hardware run. The other sizes are estimates based on the same legal stopping points. **Show slowest example** returns to the word that misses when the scan loses a single tick.

## Cost

The read-only storage is shared across all words of one format. It adds **192 bytes** for compact or general, **384 bytes** if both separate images are present. The old identity and permission fields keep their widths. Control logic and volatile registers also have a cost. [The original table-free reader](../sixteen-doors/README.md) remains available.

## Replay

Use a clone or [ZIP of this repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) with neighboring labs intact. From this directory the first command checks the stored results with Python 3.11 or newer. The second rebuilds the comparisons on Linux with make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes.

~~~sh
python3 -B verify_guide.py
python3 -B verify_guide.py --clock
~~~

The full run profiles the original sixteen routes, reconstructs the guide choices, compares all expanded intervals and runs all thirteen checks against [recorded data](results.json). The fixtures come from Sixteen Doors and The Last Crate. The four marker budgets in the viewer are schedule comparisons. Only the two-marker circuit is compiled.

For a separate SystemVerilog export, run `python3 -B guide.py 32 FRESH_FOLDER` or select 33. Set first_light BITS to match.

## Unresolved

The guide must be trusted and matched to the reader version. Its check bits detect isolated bit errors. The design assumes a one-edge ROM read. Physical speed, energy, fabrication cost and leakage remain open.
