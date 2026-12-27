# Tray Windows · PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/tray-windows/Tray-Windows.html) · [Why it works](design.md) · [Synthetic results](results.json) · [Map](MAP.md)

A tray family shares the same boundary rules. Could we tell where every possible tray count starts and stops before testing the first one? Yes. The two reader formats use the result differently.

| Rising edges | 32-bit lab | 33-bit general |
| --- | ---: | ---: |
| Previous wide and narrow tray work | 3,796,549 | 710,369 |
| New wide and narrow tray work | **152,042** | **20,008** |
| Earlier readiness | 4,966,285 | 1,970,215 |
| **New readiness** | **1,321,778** | **1,279,857** |
| First reply with immediate approval | 1,321,787 | 1,279,866 |
| Whole startup reduction | **73.38%** | **35.04%** |

The lab build removes impossible combinations before generating rows. The general build must preserve every old address, even if a row cannot describe real stock. It counts whole groups together and spends three extra private ticks recovering the selected entry. Neither build requires a lookup memory. Both keep the [earlier crate shortcut](../skip-ahead/README.md).

## Try it

1. **Wide window.** With the lower offset at one, all 51 tray counts fail the same constraint. Change the lower offset to zero. There is now a run of 50 or 49 feasible counts depending on the upper offset.
2. **Narrow window.** Both boundary rises repeat. Only one pair out of 36 works. Let just one boundary repeat, then neither. Watch the admissible pairs grow to six and then 36.
3. **Largest group.** A row is one pair of offsets. Its columns are 37 tray counts. The outlined run is the exact interval that the 32-bit reader visits. Switch to 33 bits. The scanner counts all 1,554 descriptions in one group and retains the old address positions.
4. **One step over the limit.** Compare the general-format words 6,796,801,299 and 6,796,801,300. The first is the last allowed base within an owner interval. The second would push a possible count to 256. The live hardware simulation rejected that second word before it could arm.

The player recalculates the diagrams and compares each cell with the earlier inequalities. The boot times, control probes and eight address tests are recorded digital experiments. The interface is an owner view. The internal matching and clock signals stay off the recipient’s interface.

## Reproduce

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Start in this folder under Linux with Python 3.11 or newer, make, g++, Verilator 5.020 and Yosys 0.33. The first command checks the player. The second also rebuilds and verifies the hardware results in temporary directories. Keep the neighboring labs in place and allow several minutes.

~~~sh
python3 -B verify_windows.py
python3 -B verify_windows.py --clock
~~~

To export the synthesizable sources into a fresh folder, run `python3 -B link.py NEW_FOLDER`. The assembly script removes the old tray loop and connects [windows.sv](windows.sv) and [bundle.sv](bundle.sv). It does not generate a list of intervals. No previous source files are rewritten.

## Unresolved

The two unmodified anchor and spare-place sections now take 927,494 ticks including the initial simple rules and start edge. Can a modular arithmetic bound cut that work without changing the phases already encoded? Logic delay and real memory behavior would also need physical verification.
