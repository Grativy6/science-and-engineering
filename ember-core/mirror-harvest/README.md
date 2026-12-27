# Mirror Harvest · compact PECAN

[**Download the offline bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/mirror-harvest/Mirror-Harvest.html) · [Four counting shortcuts](design.md) · [Measurements](results.json) · [Replay](#replay) · [Map](MAP.md)

The compact reader starts on **62,294 ticks**, with its first approved reply at **62,303**. It uses one phase lane, the existing 7,424 private recovery ticks and no address catalog. The general result below comes from the earlier [Sunflower Step](../sunflower-step/README.md) exact build.

| Reader | Ready | First reply | Ready margin below 65,536 |
| --- | ---: | ---: | ---: |
| Mirror Harvest · 32 bits | 62,294 | 62,303 | 3,242 |
| Sunflower Step · 33 bits | 64,815 | 64,824 | 721 |

Both times fit a 16-bit unsigned timer under the simulated startup conditions. Each saved address still uses its original 32 or 33 bits.

## Try the orchard

- Choose a row. Stepping across it changes the seven-place tray while leaving the two smaller stocks fixed. One reduced phase edge counts the whole row.
- Pick **Phase 39**. A saved owner in the seven-place tray still gets the approved answer of one tray.
- Pick **First tie** and **Second tie**. These entries occupy no addresses in this rule. Expand the boundary comparison for the two consecutive saved words across the gap.

Every live phase in this example was cold-booted. The compact reader still uses the qualified dataset rules from the previous lab. The demonstration shows synthetic private values to explain the result.

## Replay

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Use Python 3.11 or newer from this folder under Linux. The complete check also needs make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes.

~~~sh
python3 -B verify_harvest.py
python3 -B verify_harvest.py --clock
~~~

The first command checks the saved measurements and interactive viewer. The second reruns all nine experiments, including the original crate product, the power-cut sweep, the two owner pairs and the illustrated group. The Last Crate and The Short List provide the earlier comparison fixtures.

## Export

Keep the earlier sibling labs in place. In this folder run `python3 -B harvest.py FRESH_FOLDER` to export the one-lane compact circuit. Set first_light BITS=32. The optional two-source guard is a separate experiment. The reader has no input for the viewer or the verification data.

## Unresolved

Stable, immediately available protected memory, neutral startup controls and prompt approval are assumed. The reader uses more arithmetic. Actual clock rate, power and physical size remain open.
