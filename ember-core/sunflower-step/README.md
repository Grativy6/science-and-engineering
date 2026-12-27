# Sunflower Step · PECAN × Math Workshop

[**Download the offline bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/sunflower-step/Sunflower-Step.html) · [The arithmetic](design.md) · [Public and private signals](observations.md) · [Measurements](results.json) · [Replay](#replay) · [Map](MAP.md)

Chris asked how low a single phase lane could get with Math Workshop’s next-phase bound. The exact jump saved **25,990 ticks**. With additional arithmetic and packing changes the fastest measured general reader wakes at **64,815**, down **55.8%** from 146,687. The 33-bit format, old addresses and 7,424 private replay ticks stay fixed.

| General circuit | Phase visits | Ready | First approved reply | Abstract operations |
| --- | ---: | ---: | ---: | ---: |
| [The Short List](../the-short-list/README.md) | 54,642 | 146,687 | 146,696 | 6,618 |
| Workshop jump only | 28,652 | 120,697 | 120,706 | 6,746 |
| Tighter bound and crate checks | 21,789 | 78,673 | 78,682 | 6,714 |
| Four dependent bounds | 14,701 | 71,585 | 71,594 | 7,086 |
| Four bounds and exact packing | 14,701 | **64,815** | **64,824** | 7,086 |

## Try it

Choose **Workshop jump**. Each of the 35 petals is a possible starting phase for one width and set of trays. Follow the path from 0 to 14. Switch to **Four passes** and watch the same live phases survive. The additional bounds are combinational steps in series. There is still only one full landing test per edge.

Move the depth slider to see the arithmetic limit of that successor rule. Then open the paired-owner section and reveal the private signal. The same outward answers can hide different match times.

## Replay

Clone this repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Run from this folder on Linux with Python 3.11 or newer. The full replay also needs make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes.

~~~sh
python3 -B verify_sunflower.py
python3 -B verify_sunflower.py --clock
~~~

The first command checks the saved observations and viewer. The second runs eleven experiments, including the phase-by-phase comparison, boundary owners on either side of jumps, the unpruned crate oracle and both private owner pairs. The reference guard observations come from The Short List. These are synthetic inventories.

## Export

Keep the neighboring labs in place. From this directory export any of the first three circuits using `python3 -B sun.py workshop FRESH_FOLDER`, replacing workshop with tight or four as desired. Use `python3 -B exact.py FRESH_FOLDER` for exact packing. Select the first_light top with **BITS=33** in every case. These are separate builds. No runtime selector or record catalog is present.

## Unresolved

All timing is simulated with stable memory and neutral startup controls. Actual delay, area and energy need technology mapping and measurement. Exact packing adds division logic. The 64,815 figure is the lowest observed here, with no claim of a global minimum. The compact reader stays at its earlier 132,809-tick result.
