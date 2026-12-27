# The Short List · Ember Core × PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-short-list/The-Short-List.html) · [Startup arithmetic](design.md) · [Receipt guard](receipts.md) · [Measurements](results.json) · [Replay](#build) · [Map](MAP.md)

Both simulated readers are now under **150,000 ticks with one phase lane**. The compact build retains every previous address and the full private replay.

| Reader | Room to Spare | New ready | First authorized reply |
| --- | ---: | ---: | ---: |
| Compact · 32 bits | 272,472 | **132,809** | 132,818 |
| General · 33 bits | 146,687 | **146,687** | 146,696 |

The compact circuit trades more arithmetic for fewer ticks. The general control is unchanged. Clocks assume stable protected memory, neutral startup controls and prompt approval.

## Try Chris’s nametag idea

Start with **Bus copy**, then **Live chips**, then **Stale marked live**. Compare the names-only output with the guard attached to the actual simulated reader. A local port can distinguish an untrusted copy if the port is trustworthy. If an upstream device wrongly asserts a fresh event, the guard has no way to discover the difference.

In the hands-on panel, close the window, open it, then tap Ember and Cinder. The small guard remembers the next expected receipt in two bits. An independent owner still has to approve. Try the final veto and the history hold to see why those checks matter.

## Build

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Keep the neighboring labs in place. In this folder use Python 3.11 or newer on Linux. The full check also uses make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes.

~~~sh
python3 -B verify_list.py
python3 -B verify_list.py --clock
~~~

The first checks the viewer and saved comparisons. The second runs all eight experiments including the complete ordered stream, the unpruned crate test and the optional receipt guard. It uses the four historical late-veto cases from The Last Crate.

To export the hardware, start in the same directory. Run `python3 -B assemble_list.py 32 FRESH_FOLDER` for the compact reader or choose 33 for the control. Set first_light BITS to match. The [separate optional guard](next_receipt.sv) and [integration test](route_test.sv) are exercised by [receipts.py](receipts.py). The export is the base reader. The comparison-only names wire is never connected to a live request input.

## Unresolved

The compact reader retains its original dataset restrictions. Gate area and frequency after mapping, physical port identity and freshness across independent resets remain open. The guard uses one fixed question and two ordered local senders.
