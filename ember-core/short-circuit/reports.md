# Short Circuit · reproducing the results

[Start](README.md) · [Timing model](design.md) · [Summary data](results.json) · [Scripts](MAP.md)

Run from this folder in an extracted copy of the full repository. The default check uses Python 3.11 or newer. It checks the measured constraints, release ticks, interval and functional records, arithmetic, direct clock brackets, selected SystemVerilog hashes, and generated page. It needs no installation of electronic design tools.

~~~sh
python3 -B verify_short.py
~~~

Add `--rtl` to recompile the two finalist alternatives for both formats and run the finite arithmetic checks, interval order, original loads, maximum-depth cases, one-event cuts, traces, permission and bit-flip controls. This uses a Linux environment with Verilator, Icarus Verilog, make and a C++17 toolchain, as in [Quarter Turn](../quarter-turn/README.md). Each finalist pair reproduces 455 startup probes, 96 deepest-section cases, 179,904 aligned event comparisons and 3,072 one-bit guide corruptions. Digital gate replay used 59 compact and 60 general reply cases per pair. [All recorded results](replays.json) remain available without compiling.

## Measured cases

The unplaced timing estimates inherit the original [flow, source library and constraints](../against-the-clock/reports.md). Every cell path received the same final checks. The range-bounds trial already passed the intermediate reset guard before the last common buffers, which is why its intermediate margin has a positive sign. The complete timing text and relative-path Tcl are included as line arrays in each case file. External cell libraries, executable packages, large generated netlists and machine-specific logs are excluded.

| Change | Compact · 32 | General · 33 |
| --- | --- | --- |
| Reciprocal control | [Compact](reports/bench/32.json) | [General](reports/bench/33.json) |
| Range bounds | [Compact](reports/narrow/32.json) | [General](reports/narrow/33.json) |
| Reply logic | [Compact](reports/quick/32.json) | [General](reports/quick/33.json) |
| Single width | [Compact](reports/scaled/32.json) | [General](reports/scaled/33.json) |
| Rank offsets | [Compact](reports/ranked/32.json) | [General](reports/ranked/33.json) |

Read the winners’ plain text reports for [compact](reports/32-margin.rpt) and [general](reports/33-margin.rpt), or inspect the 23.8 MHz checks for [compact](reports/32-mhz23.8.rpt) and [general](reports/33-mhz23.8.rpt). Positive minimum slack and setup slack at a tested period are required along with transition checks. The model leaves physical clock distribution, process corners and power untested.

## Optional gate rebuild

Use the same tool versions and provide your own pinned typical Liberty file as described in [Against the Clock](../against-the-clock/reports.md). Set LIBERTY to its absolute path. The following example rebuilds compact. Use b=33 and v=scaled for the other selected design. Earlier versions use v=narrow or v=quick and can omit the optional rate sweeps. The separate reciprocal control uses the original preparation and this folder's direct.py instead.

~~~sh
set -eu
b=32
v=ranked
work=$(mktemp -d)
root="$work/$v"
python3 -B stage.py "$root" setup "$LIBERTY"
python3 -B stage.py "$root" "$b" "$v"
for step in direct analyze logic
do
  python3 -B "../against-the-clock/$step.py" "$root" "$b" 2
done
python3 -B rates.py "$root" "$b" "$work/rates"
python3 -B rates.py "$root" "$b" "$work/rates" --extra
~~~

The sample commands assume a Linux host with the external tools already installed. Each run writes to its own fresh working directory. Instructions for a new mapping are separate from checking the attached timing reports.
