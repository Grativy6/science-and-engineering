# Photo Finish · timing evidence

[Overview](README.md) · [Timing assumptions](design.md) · [Source map](MAP.md)

## Check the race

Extract the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and run the following command in this folder with Python 3.11 or later.

~~~sh
python3 -B verify_finish.py
~~~

This checks the complete edge-pair timing calculations and controller samples against the retained measurements and regenerates the page in memory. Add `--rtl` to recompile the paired controllers in a temporary folder on Linux with Verilator, a C++17 compiler and make. The original checks used Verilator 5.020, g++ 13 and Python 3.12. The [prior schedule fixtures](../both-ends/replays.json) also have a [full rebuild](../both-ends/reports.md).

## Read the measurements

| Format and clock | Timing data | Setup limit | Halfway between the two new times | Tie against eight edges |
| --- | --- | --- | --- | --- |
| 32 bits · two edges | [Numbers](runs/32x2/measurements.json) | [Report](runs/32x2/margin.rpt) | [Midpoint](runs/32x2/middle.rpt) | [Tie](runs/32x2/eight.rpt) |
| 32 bits · four phases | [Numbers](runs/32x4/measurements.json) | [Report](runs/32x4/margin.rpt) | [Midpoint](runs/32x4/middle.rpt) | [Tie](runs/32x4/eight.rpt) |
| 33 bits · two edges | [Numbers](runs/33x2/measurements.json) | [Report](runs/33x2/margin.rpt) | [Midpoint](runs/33x2/middle.rpt) | [Tie](runs/33x2/eight.rpt) |
| 33 bits · four phases | [Numbers](runs/33x4/measurements.json) | [Report](runs/33x4/margin.rpt) | [Midpoint](runs/33x4/middle.rpt) | [Tie](runs/33x4/eight.rpt) |

Each folder includes the Tcl input and timing text for every run. The eight-edge measurements are shared with [Both Ends](../both-ends/reports.md). The audit covers 168 ordered edge pairs per wiring assumption across both formats. The [compiled trace comparison](paired.json) checks 162,672 logical steps across 96 startup histories. The four newly mapped designs replayed 238 selected replies. No physical device was tested.

## Optional fresh mapping

Use the [tools and pinned research library](../against-the-clock/reports.md). Set LIBERTY to the absolute path of the typical Liberty file. Start in this folder with several GiB of scratch space. Run both clock choices before the midpoint calculation.

~~~sh
set -eu
work=$(mktemp -d)
root="$work/trials"
python3 -B stage.py "$root" setup "$LIBERTY"
for b in 32 33
do
  for r in 4 2
  do
    python3 -B stage.py "$root" "$b" "$r"
    python3 -B ../against-the-clock/analyze.py "$root" "$b" "$r"
    python3 -B race.py check "$root" "$b" "$r"
  done
  for r in 4 2
  do
    python3 -B race.py middle "$root" "$b" "$r"
    python3 -B race.py keep "$root" "$b" "$r" "$work/reports"
  done
done
~~~

The new mapping depends on the toolchain. The frozen comparison uses its original cell and wire models. No placement, routed geometry, physical library files or private model data are bundled.
