# At Retirement · portable replay

[Open the viewer](At-Retirement.html) · [Instruction contract](instruction.md)

Use Python 3.11 or newer with assertions enabled. The full run adds Icarus Verilog and vvp, Yosys and berkeley-abc. All build products are temporary. No model checkpoint or process library is required.

```sh
python3 -B replay.py
python3 -B replay.py --all
```

The first command checks the pinned earlier designs, generated variants and 26 recorded synthetic programs. The second repeats the clocked traces, whole first-word comparison and symbolic checks. The recorded flow used Icarus 12.0 and Yosys 0.33. A different optimizer may need a separate equivalence check if it retains a nonconstant expression after reduction.

- [Instruction stage](offer.sv) · [Core](ember_offer_core.sv) · [Gate](retirement_gate.sv) · [Integrated top](ember_pecan.sv)
- [Derivation](assemble.py) · [ROM cases](programs.py) · [Simulation](simulate.py) · [Symbolic runner](formal.py)
- [First words](test/isa.sv) · [Clocked programs](test/run.sv) · [Symbolic reference](test/spec.sv)

The source kit carries exact earlier RTL under baseline. Inside the workspace the same files are read from Ember Core and Made This Turn. The two descriptive inputs of the portable conditional program are synthetic. No private model values are in the kit.
