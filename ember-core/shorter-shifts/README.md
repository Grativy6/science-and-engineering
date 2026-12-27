# Shorter Shifts · Ember Core × PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/shorter-shifts/Shorter-Shifts.html) · [How it works](design.md) · [Eight papers and a test](walk.md) · [Evidence](results.json) · [Map](MAP.md)

Both readers wake before 500,000 ticks with **two phase lanes**. The 33-bit reader also makes it with **one**. These are measured clock edges on complete simulated readers with stable saved words and immediate, neutral startup controls.

| Format | Phase lanes | Ready | Earliest reply | Ready margin |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32 bits | 1 | 577,745 | 577,754 | 77,745 over |
| Compact · 32 bits | **2** | **496,146** | **496,155** | **3,854 under** |
| General · 33 bits | **1** | **496,043** | **496,052** | **3,957 under** |
| General · 33 bits | 2 | 432,435 | 432,444 | 67,565 under |

Open the player locally in a browser. The upper controls compare [Under a Million](../under-a-million/README.md) to the new arithmetic at the same lane count. The old six-lane compact schedule misses by 1,210 ticks. The new two-lane circuit finishes with room to reply. Settings above two for the new design are predictions.

In **The mirror test**, reverse two groups, then withdraw on tick nine. Reversing the groups demonstrates a deliberately wrong assignment in the software model. Withdrawing shows the actual veto behavior. A visible Hold and a silent output are different.

The public scan counts repeated or mirrored arrangements using arithmetic. The private side restores the original order. All nine answer rules, the recovery window and the earlier permission gate remain in place. The lab format retains an empirical restriction to its qualified datasets. Use the general reader when that qualification is unavailable.

## Replay

Clone this repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and keep the neighboring labs in place. Run from this directory under Linux with Python 3.11 or newer. The full replay needs make, g++, Verilator 5.020 and Yosys 0.33 and takes several minutes.

~~~sh
python3 -B verify_shifts.py
python3 -B verify_shifts.py --clock
~~~

The first checks the viewer against the saved results and the previous lab. The second also runs all seven experiments, feeding freshly measured IDs into the two follow-up checks. Full builds use temporary directories. To export one reader, run `python3 -B compose.py NEW_FOLDER 1` or use 2 for two lanes. Set the top-level first_light parameter BITS to 32 or 33. The circuit takes no input from the result files.

## Unresolved

The compact build traded fewer lanes for a longer arithmetic path. Its one-lane version is still 77,746 ticks away from a strict pass. Physical frequency, mapped logic area and power remain unmeasured.
