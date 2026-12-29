# Made This Turn · portable test kit

[Open the timing board](Made-This-Turn.html) · [Read the argument](argument.md)

Compare **Old copy arrives**, **Fresh offer**, then **Old at capture**. Tap any cell of the Proposal row to change the test waveform. The final two cases have identical electrical inputs. The separate slider models a trusted bound on all copies.

## Run

Use Python 3.11 or newer with assertions enabled. The first command uses only the standard library. The second adds Icarus Verilog, vvp, Yosys and berkeley-abc.

```sh
python3 -B replay.py
python3 -B replay.py --all
```

The symbolic runner expects the pinned flow to reduce the OR of all discrepancies to constant zero. A different optimizer might need an independent equivalence check. The recorded flow used Yosys 0.33 and Icarus Verilog 12.0.

[Gate](made_this_turn.sv) · [Host grant fixture](binding.py) · [Histories](histories.py) · [Scenario record](histories.json) · [Simulation](simulate.py) · [Clocked fixture](test/slots.sv) · [Formal comparison](formal.py)

The kit contains exact copies of the earlier gate and host fixture under baseline. The checkout uses the adjacent One Bit In project. The tests assume local trust signals, synchronous observations and one pre-bound operation. The two clocks in the paired fixture align the designs for comparison. Each circuit uses a single clock.
