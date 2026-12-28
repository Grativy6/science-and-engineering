# Until Heard · replay and evidence

[Experiment](README.md) · [Agreement and limits](design.md) · [Map](MAP.md)

The viewer uses representative histories from the checked digital model. No physical device or trained model is required.

## Check the release

Use Python 3.12 in the extracted [complete repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). From this folder, run `python3 -B replay.py`. This checks the recorded results, repeats the finite exploration and compares the page against its sources.

For a fresh Linux build, use Icarus Verilog 12.0, Verilator 5.020, make and a C++17 compiler on PATH. For area estimates, also use Yosys 0.33, Berkeley ABC and the file at the library URL in [the technology record](../on-the-wire/sources.json). Use the executable name berkeley-abc or set ABC to its full path without spaces. Exact mapping counts depend on the tool versions. The following alternatives build in temporary directories.

~~~sh
python3 -B replay.py --rtl
python3 -B replay.py --rtl --liberty /path/to/NangateOpenCellLibrary_typical.lib
~~~

## What the tests cover

- [Standalone checks](evidence/audit.json) compare 23,040 controller steps against an independent state model. The cold-start test runs the actual controller from every stored byte pair with the old grant held high. The reachable state exploration groups bytes into zero, full and intermediate, allowing further cuts during recovery. It assumes only the addressed byte can change, towards its target.
- [Compact trials](evidence/final/32.txt) and [general trials](evidence/final/33.txt) retain all 119 ordinary answers and policy holds. Each reader faces four write operations, 256 interruption masks per operation and three supply choices. The 6,144 interrupted writes include no progress and full completion. Stall controls delay each operation before the cut.
- Each complete reader also faces three runs with eight interruptions to the same exchange. All six recoveries required the grant to return to neutral and a fresh owner action before a new read could answer. The source identities are listed for [compact](evidence/final/32.json) and [general](evidence/final/33.json).
- [Cell counts](evidence/cost.json) cover the unplaced controller with state recoding disabled. The library area excludes storage, voltage supervisors, wiring and the existing PECAN readers.

## Unresolved

A completed exchange records that authority ended. The acknowledgment cannot distinguish withdrawal, power loss and a completed read. The asynchronous pulse and rail behavior still need physical characterization.
