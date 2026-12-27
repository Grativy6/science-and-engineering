# The Last Crate · PECAN on one lane

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-last-crate/The-Last-Crate.html) · [See the arithmetic](design.md) · [Measurements](results.json) · [Replay](#replay) · [Map](MAP.md)

**Both simulated readers wake in fewer than 500,000 ticks with a single phase lane and no lookup table.**

| One-lane build | Previous ready | New ready | Earliest reply | Ready margin |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32 bits | 577,745 | **467,838** | 467,847 | 32,162 |
| General · 33 bits | 496,043 | **496,043** | 496,052 | 3,957 |

The compact reader saves 109,907 ticks, about 19%. Every saved address stays in its original order. The unchanged general format serves as the control. Measurements assume stable protected memory, neutral startup controls and prompt confirmation for the first answer.

## Try the puzzle

1. Start at case **1**. One peach and four peaches need different numbers of trays, but the shipment is the same. The chip remembers the match.
2. Choose **Find tray match**. Three peaches and six peaches now both need three trays. That settles which rule gets to represent the record.
3. Choose **+ Extra possibility**. The additional row breaks the agreement. The reader holds the tray answer and uses the crate rule.
4. Switch to case **2** for a surprise. The mass rule gets there before either the crate or alignment rules.

Each of the five examples loads a real synthetic ID into simulated hardware. The viewer replays the measured replies as the owner adds peaches. The private alternatives explain the experiment. The saved word never enters the public counter.

## Circuit

[Shorter Shifts](../shorter-shifts/README.md) supplies the one-lane phase arithmetic. We change only the compact [crate counter](closing.sv). For a candidate number of crates, two endpoint comparisons detect whether all inventories can agree on trays. An invoice match is provisional until later tray counts are ruled out. All 398 pending edges were interrupted individually in a reset simulation.

## Replay

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Keep the neighboring labs in place. In this folder use Python 3.11 or newer on Linux. The second command rebuilds the readers and checks all eight experiments with make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes.

~~~sh
python3 -B verify_crate.py
python3 -B verify_crate.py --clock
~~~

The full verification feeds fresh boundary observations into the mirror test and freshly recorded reset results into the owner movement test. The viewer uses the recorded measurements. The circuit has no input for the test data.

[Export](reader.py) from this directory with `python3 -B reader.py 32 NEW_FOLDER` or choose 33 for the unchanged control. Set the top-level first_light BITS parameter to the selected format.

## Unresolved

Yosys found 32 additional abstract operations in the compact design. The longest crate path was unchanged in operation count. A physical implementation still needs timing, area and energy measurements. The compact format retains its original dataset restriction.
