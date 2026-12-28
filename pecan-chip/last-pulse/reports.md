# Last Pulse · evidence and replay

[Bench](README.md) · [Assumptions, data sheet and sizing](design.md) · [Map](MAP.md)

Use Python 3.12 in this directory of the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Run `python3 -B replay.py` to check the stored gate traces, recompute voltage and ramp limits, and compare the viewer with its inputs.

The optional Linux build uses Icarus Verilog 12.0, vvp and Yosys 0.33 on PATH. For cell estimates, supply Berkeley ABC and the typical library at the library URL in [the technology record](../../ember-core/on-the-wire/sources.json). Set ABC to its executable path without spaces if the executable name is not berkeley-abc. Tool versions can change the mapping.

~~~sh
python3 -B replay.py --rtl
python3 -B replay.py --rtl --liberty /path/to/NangateOpenCellLibrary_typical.lib
~~~

## What ran

- [Clocked trials](evidence/final/pins.txt) check 8,192 tags, 256 enrollment choices and 256 model-session values in a synthetic G1 fixture. Exactly one tag matched. All 21 late-change cases withheld release. The two recording-power choices agreed across 206,395 samples of the protected interface.
- [The identity check](evidence/final/identity.txt) covers six steps with a fixed reset and admission schedule. [Removing the chip comparison](evidence/final/unbound.txt) lets the wrong enrolled device start. The verified local origin, owner inputs, atomic memory, and fixed eight-bit example label are assumptions.
- [Tag reconstruction](evidence/final/reconstruct.txt) covers every request and word on which the existing amber seat rule spends. A [ten-step comparison](evidence/final/equivalent.txt) checks the [earlier gate](evidence/before.sv) against the reduced implementation. The [earlier](evidence/test/audit.json) and [later](evidence/final/audit.json) mapping records show a reduction from 335 to 277 standalone logic cells. The final connectivity walk finds no path from recorder power to any protected output.
- [The sizing model](evidence/final/reserve.json) compares 23,328 parameter combinations and 344 cut-time cases. The six viewer scenarios are compiled digital results with a separate assumed load envelope. The first passing E12 value is conditional on these inputs.

## Unresolved

This experiment does not implement model attestation or physical power management. No circuit was fabricated. Test isolation, actual rail transients and the trusted approval path before applying the estimates to a device.
