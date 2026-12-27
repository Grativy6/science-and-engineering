# Room to Spare · two PECAN readers on one lane

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/room-to-spare/Room-to-Spare.html) · [Arithmetic and timing](design.md) · [Measurements](results.json) · [Replay](#build) · [Map](MAP.md)

Both simulated readers pass the 400,000-tick target with one phase lane. Startup includes the full public scan, a fixed 7,424-tick private recovery and all existing validation. Memory is stable and available at reset, and controls start neutral.

| Reader | Previous ready | New ready | Fewer ticks | First approved reply |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32 bits | 467,838 | **272,472** | 41.8% | 272,481 |
| General · 33 bits | 496,043 | **146,687** | 70.4% | 146,696 |

**Try the slider.** Turn off tray and crate grouping and choose **Smallest**. The private step gets shorter but both readers miss the target. Pick **Best in sweep**. Both now pass. Turn grouping back on to return to the measured hardware simulation. The other settings are arithmetic predictions.

**Try the diagonal.** At end position 6 the counter adds 6,043 addresses in one operation. At 7 it adds none. The same four running totals keep moving so it is ready to count position 8. The owner is always restored in the old column order.

## Build

Keep the adjacent labs in place. To export the compact SystemVerilog tree run `python3 -B pack.py 32 FRESH_FOLDER` from this directory. For general use 33 instead. Set first_light BITS to the same format. [Replay and verification](verify_spare.py) use Python 3.11 or newer on Linux. The full replay also uses make, g++, Verilator 5.020 and Yosys 0.33.

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Start in this directory. Allow several minutes for the second command.

~~~sh
python3 -B verify_spare.py
python3 -B verify_spare.py --clock
~~~

The first checks the recorded answers and the viewer. The full run compares six fresh experiments to the saved results, including the deepest live positions found in each new group. The four historical late-veto profiles come from The Last Crate. All temporary builds are isolated. No measured result file, viewer array or table of offsets is loaded into the reader.

## Unresolved

The compact format still depends on its original qualified datasets. The best schedule is specific to this family of circuits. The two readers use more arithmetic than [The Last Crate](../the-last-crate/README.md). Physical clock, area and energy remain unmeasured.
