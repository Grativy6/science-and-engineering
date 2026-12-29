# The Far End · portable replay

[Open the viewer](The-Far-End.html) · [Proof and limits](argument.md)

Try **False Birch**, **One quiet swap**, **It stays crossed**, **Ready tick**, and **Exact copy**. The wires are selectable in the first four. The separate slider shows the effect of digitizing one conductor intended to carry A’s zero.

## Source checks

Use Python 3.11 or newer with assertions enabled. The first command uses the standard library. The full run also requires Icarus Verilog, vvp, Yosys and berkeley-abc on the path.

```sh
python3 -B replay.py
python3 -B replay.py --all
```

For separate clocked and symbolic checks run the following.

```sh
python3 -B simulate.py
python3 -B formal.py
```

The proof runner checks that the OR of the clean-trace differences is a literal zero after functional reduction. Other tool versions may leave an equivalent nonconstant circuit structure and need a separate equivalence check. The recorded flow used Yosys 0.33 and Icarus 12.0.

- [Endpoint checks](far_end.sv) · [Seven check ticks](pilots.sv)
- [Wire fixture](test/wires.sv) · [Expected answers](trials.py) · [Saved comparisons](results.json)
- [Endpoint obligations](test/proof.sv) · [Pilot obligations](test/pilot_proof.sv)
- [Original dependency digests](baseline.sha256). The kit includes the checked sources under baseline. A full checkout uses the neighboring All Five and Every Handoff studies.

The comparison groups give total trials followed by counts of accepts for earlier, echo, pilot and level readers. A refusal or a reset releases no name. The four mask tables are ordered by integer mask 0 through 31, high bit on the left. Null denotes refusal. The four-level circuit begins at the digitized sample. No analog components are included.
