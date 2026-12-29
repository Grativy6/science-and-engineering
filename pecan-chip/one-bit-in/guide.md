# One Bit In · run the example

[Interactive view](One-Bit-In.html) · [Design and limits](argument.md)

Use Python 3.11 or newer with assertions enabled. Only the second command requires Icarus Verilog, vvp, Yosys and berkeley-abc.

```sh
python3 -B replay.py
python3 -B replay.py --all
```

The source runner uses temporary directories. The symbolic comparison used Yosys 0.33 and the pinned ABC build. A different optimizer may leave a more complicated expression and need another equivalence check.

[Host fixture](boundary.py) · [Cases](cases.json) · [Circuit](one_bit_in.sv) · [Controls](test.sv) · [Host replay](test_host.sv) · [Reference](proof.sv) · [Symbolic runner](formal.py)

The test assumes an independently controlled manifest, sampling times, private cue, current slot, stop and owner grant. The model tag, the one-use token and the physical device label serve different purposes. This kit makes no hardware connection.
