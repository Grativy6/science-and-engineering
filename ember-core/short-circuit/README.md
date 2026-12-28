# Short Circuit · PECAN

[**Try the two-edge reader**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/short-circuit/Short-Circuit.html) · [Why it works](design.md) · [Bench record and reproduction](reports.md) · [Map](MAP.md)

**Try 24 MHz and switch from compact to general.** In the timing runs, compact misses the falling edge by 100 ps. General has 242 ps left. At 23.8 MHz both meet their deadlines. The two readers would answer in 39.96 µs and 39.62 µs respectively, counting from the first rising edge.

| Two-edge reader | Critical half-cycle | Estimated primary limit | First reply near limit | Speed ratio | Mapped cells |
| --- | ---: | ---: | ---: | ---: | ---: |
| Compact · 32 bits | 41.113 → 20.934 ns | 12.162 → 23.885 MHz | 78.20 → 39.82 µs | 1.964× | 592,295 → 445,805 |
| General · 33 bits | 40.243 → 20.591 ns | 12.424 → 24.282 MHz | 75.90 → 38.83 µs | 1.954× | 301,630 → 229,540 |

The main gain came from counting how many bits the arithmetic actually needs. An earlier attempt to speed up all constant divisions made the larger circuit exceed one million cells with very little benefit. The final compact reader also computes the offsets for several groups without waiting for the previous selection. General runs slightly faster with the preceding design. [All five experiments and the control](results.json) are available in the viewer.

One lane, 16 routes and the same 192-byte guide. Compact still does 1,882 private steps and replies on rising tick 952. General does 1,866 and replies on 944. The selected arithmetic changes reduced modeled elapsed time by 49.1% and 48.8%. All clocks, grants and end-of-turn checks kept their existing schedules.

These are pre-layout estimates for the complete readers with ideal clocks, the original research cell library, estimated wire loads and 50 ps clock uncertainty. A chip has yet to be built. Measured clock brackets, pin-only sensitivity and the effects of changing the last design choice are in the [design notes](design.md).

## Reproduce the comparison

Download the HTML and open it offline. The checks need the full [repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and Python 3.11 or later. From this folder under Ubuntu, run the following commands to check the retained results and export the selected SystemVerilog to two fresh directories.

~~~sh
python3 -B compare.py
python3 -B page.py --check
work=$(mktemp -d)
python3 -B export_pair.py 32 "$work/compact"
python3 -B export_pair.py 33 "$work/general"
~~~

## Unresolved

Compact's remaining limit starts in the scanner mask. General's starts in the decoder's selected packet. The next useful comparison would put both designs through placement and routing. The 256-tick question remains open.
