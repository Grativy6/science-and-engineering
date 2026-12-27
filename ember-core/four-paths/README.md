# Four Paths · PECAN on a 14-bit timer

[**Download the offline bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/four-paths/Four-Paths.html) · [How it works](design.md) · [Measurements](results.json) · [Replay](#replay) · [Map](MAP.md)

Both one-lane readers pass the 16,384-tick target in simulation, including the first approved answer. The address words, original ordering and permission checks stay intact.

| Format | Previous ready | New ready | First reply | Reply margin below 16,384 |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32 bits | 32,547 | **15,583** | 15,592 | 792 |
| General · 33 bits | 31,812 | **14,846** | 14,855 | 1,529 |

## Try it

1. Select the compact reader and compare **00** with **11**. Each bar is a different boot. Only one route runs. Turn off the internal signals to see why both examples give the same public answer.
2. Try **General**. It has a much longer wait in the first range. Its first threshold sits immediately before the old equal-weight mirror pair.
3. In **Cut the widths in half**, step through five decisions. The fifth discards width 1. Compare the two saved words at the ends of the recovered phase. Both match on private tick 1,547 but their owners differ.
4. Open **A tick too early**. The last edge still matters.

## Replay

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Start here under Linux with Python 3.11 or newer. The full replay needs make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes for the twelve tests, including the 4,608 individual cold starts in the reserved gap.

~~~sh
python3 -B verify_paths.py
python3 -B verify_paths.py --clock
~~~

The first command checks the saved data and offline viewer. The full run rebuilds the readers and compares all twelve fresh results with the measurements. It uses the published prior fixtures from The Fork and The Last Crate.

## Export

Use Python 3.11 or newer with g++ and keep the adjacent labs in place. Run `python3 -B paths.py 32 FRESH_FOLDER` or select 33. Set the top module first_light BITS to match. The build derives three format boundaries before exporting SystemVerilog. The hardware does not load recorded data or a lookup memory.

## Unresolved

The selector now has two private bits. Neither the route nor the internal recovery trace belongs on a public bus. The measurements assume stable protected memory, neutral startup controls and prompt permission. Physical timing and leakage remain untested.
