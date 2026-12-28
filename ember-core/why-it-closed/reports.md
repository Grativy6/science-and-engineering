# Why It Closed · evidence and replay

[Start](README.md) · [Design and assumptions](design.md) · [Map](MAP.md)

Extract the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). In this directory use Python 3.12 to run `python3 -B replay.py`. This reviews the recorded evidence and rebuilds the offline page in memory.

For a fresh Linux run use Icarus Verilog 12.0, Verilator 5.020, Yosys 0.33, make and a C++17 compiler. The optional mapping uses Berkeley ABC and the typical library specified under library in the [technology pins](../on-the-wire/sources.json). The executable name is berkeley-abc, or set ABC to the path without spaces. Tool versions affect mapped counts and exact SAT reports.

~~~sh
python3 -B replay.py --rtl
python3 -B replay.py --rtl --liberty /path/to/NangateOpenCellLibrary_typical.lib
~~~

## Follow the evidence

- [Compact](evidence/trials/32.txt) and [general](evidence/trials/33.txt) reached 11,603 simulated turns together. The [compact](evidence/trials/32.json) and [general](evidence/trials/33.json) input manifests identify the compiled sources. Of 4,608 signing interruptions, 2,304 left one mark, 1,152 left two, and 1,152 left neither. The test forced a second loss during stalled repair for each one-mark outcome. Counts describe digital masks, not measured odds.
- [Earlier history on compact](evidence/history/32.txt) and [general](evidence/history/33.txt) covers 48 additional final turns. Columns give the prior length and label sequence, whether a half was written, the true event, local data strobe, retained W and A, seven observations of W/A/command/reason, then the final label. The recovering observer receives neither ground truth nor the pre-cut strobe. [Controller frames](evidence/traces.json) drive the separate receipt view.
- [Cold boot and cleanup](evidence/audit/cold.txt) checks all byte pairs and 2,048 interrupted cleanup cases. [Subset counts](evidence/analysis.json) include repeated repairs and torn collection. [Symbolic result](evidence/audit/proof.txt) and [failing control](evidence/audit/control.txt) test the isolated receipt code. The symbolic check excludes zero surviving evidence from exact recovery.
- [Mapping](evidence/audit/mapping.json) covers the standalone control and receipt logic, excluding memory, supply supervision, the data-observation tap, reader and routing. These are research simulations. No physical power was switched.

## Unresolved

Use a fresh slot for the new format. The original controller's FF acknowledgment has no reason information. Arbitrary corruption, minimum write energy and a durable collector are outside this model.
