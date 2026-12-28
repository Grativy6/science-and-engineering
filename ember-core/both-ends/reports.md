# Both Ends · evidence and replay

[Overview](README.md) · [Arithmetic and timing assumptions](design.md) · [Source map](MAP.md) · [Result table](results.json)

## Quick check

Download the [whole repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and extract it. From this directory use Python 3.11 or newer.

~~~sh
python3 -B verify_both.py
~~~

The command recomputes the clock periods from the recorded paths, checks the interval and owner counts and response samples, then checks the offline page. Add `--rtl` on Linux with Verilator, a C++17 compiler and make to compile the circuits and reproduce all thirteen digital results. These runs can take several minutes. The binary interval stream uses little-endian 32-bit unsigned fields. The original tools used Linux x86-64, Python 3.12, Verilator 5.020, g++ 13 and Yosys 0.33. The structure check needs Yosys on PATH.

## What the tests cover

- [Recorded runs](replays.json) include all 790,311 compact and 1,304,749 general intervals in their original order. The calculation scores both directions wherever the address midpoint falls inside a leaf. The independent integer and compiled checks use the same guide image as [Pocket Guide](../pocket-guide/README.md).
- Each schedule has 455 synthetic startup probes across the two formats. The deepest cases include each of the 48 sections per format and a test with one fewer replay step. The direction checks compare both sides of a midpoint to independent owners. Separate controls inject 6,144 one-bit faults across seven- and eight-slot builds. The phase and gate checks include the eighth edge on which the seven-slot design only watches for a veto.
- The full eight-slot netlists replayed 119 selected authorized questions with zero mismatches. The timing experiment used 64 ordered pairs of clock edges for each format under each wiring assumption. Scan coverage does not imply a full cold start at every address or a general proof of hardware behavior.

| Evidence | Compact | General |
| --- | --- | --- |
| Collected measurements | [32-bit data](runs/32x8/measurements.json) | [33-bit data](runs/33x8/measurements.json) |
| Nominal timing | [Report](runs/32x8/margin.rpt) · [Constraints](runs/32x8/margin.tcl) | [Report](runs/33x8/margin.rpt) · [Constraints](runs/33x8/margin.tcl) |
| Break-even period against Short Circuit | [Report](runs/32x8/tie.rpt) | [Report](runs/33x8/tie.rpt) |
| 6 MHz | [Report](runs/32x8/six.rpt) | [Report](runs/33x8/six.rpt) |
| Pin loads only | [Report](runs/32x8/margin_pins.rpt) | [Report](runs/33x8/margin_pins.rpt) |

Each folder includes the original synthesis measurements and positive and negative timing controls. The Tcl files use relative library paths. No cell library or tools are embedded.

## Optional fresh timing run

Use the tools and the exact typical Liberty file specified in [Against the Clock](../against-the-clock/reports.md). Set LIBERTY to the absolute path. The temporary folder needs several GiB of free space for the intermediate designs. Work through the two formats in sequence.

~~~sh
set -eu
work=$(mktemp -d)
root="$work/trials"
python3 -B stage.py "$root" setup "$LIBERTY"
for bits in 32 33
do
  python3 -B stage.py "$root" "$bits"
  python3 -B timing.py "$root" "$bits"
  python3 -B rounds.py "$root" "$bits"
  python3 -B logic.py "$root" "$bits" 8
  python3 -B retain_runs.py "$root" "$bits" "$work/reports"
done
~~~

The commands use the local external tools to generate fresh measurements. Pin counts, timing and netlist identifiers can change with the toolchain. The single-corner model excludes real clock-tree insertion, manufacturing variation, memory wake-up and physical power.
