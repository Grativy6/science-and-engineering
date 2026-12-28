# Last Call · evidence and replay

[Try the reader](README.md) · [Contract and proof](design.md) · [Map](MAP.md)

## Recorded checks

Extract the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). From this folder run `python3 -B replay.py` with Python 3.11 or later. It checks the saved edge positions, expected outcomes, guard proof results, fixture identities, timing checks and offline viewer. The public example uses synthetic inventory records. All tests are simulations or software checks.

| Reader | Reference | Guarded | SAT | Timing |
| --- | --- | --- | --- | --- |
| Compact | [Original](evidence/sweep/32-original.txt) | [Last Call](evidence/sweep/32-protected.txt) | [Check](evidence/proof/865-actual.txt) | [Results](evidence/rise/865/results.json) |
| General | [Original](evidence/sweep/33-original.txt) | [Last Call](evidence/sweep/33-protected.txt) | [Check](evidence/proof/852-actual.txt) | [Results](evidence/rise/852/results.json) |

Each sweep starts at index 0, the first rising edge. Even indices are rises and odd indices are falls. Each digit stands for a separate turn with a single interruption at that position. Zero means silence and one means the answer appeared. In the named trials −1 is silence and 65535 denotes a held response. The signal trace shown between samples is schematic. It gives the order of events, without a physical pulse width.

The 27,934 turns include 24,024 one-sample veto cases on the protected readers. The reference had eight rising checks for the chosen permit. It missed a brief loss at the last fall. Both circuits missed a change hidden entirely between clock samples. The new circuit stopped when the source retained a notice through the final decision. The guarded design assumes one trusted issue after reset. Changes outside the sampled interface remain a responsibility of the source.

## Fresh runs

Use Linux with Python 3.12, make, g++ with C++17, Verilator 5.020, Yosys 0.33, Berkeley ABC and OpenSTA 2.0.17. Use the library linked under `library` in the [technology pins](../on-the-wire/sources.json). Executable names are `verilator`, `yosys`, `berkeley-abc` and `sta` on PATH. ABC and STA may also be set to paths without spaces. No network or hardware access is needed during the run.

~~~sh
python3 -B replay.py --rtl
python3 -B replay.py --proof
python3 -B replay.py --rtl --liberty /path/to/NangateOpenCellLibrary_typical.lib
~~~

The last run includes both earlier checks and the standalone area and timing estimates. Rebuilds use temporary folders. Logic mapping, names and timing can change with tool versions. Use the pinned stack for the recorded comparison.

The two deliberate failures isolate a [missing live input](evidence/proof/865-late.txt) and an [ignored duplicate issue](evidence/proof/865-duplicate.txt). The small timing fixture has one decision register. It receives an already qualified veto. The [pass](evidence/rise/852/pass.rpt) and [miss](evidence/rise/852/miss.rpt) straddle the modeled setup boundary by about 10 ps. The full guarded readers have no new routing estimates.

## Unresolved

The issuer must preserve the withdrawal across resets and report it before the decision. The present circuit does not implement that handshake.
