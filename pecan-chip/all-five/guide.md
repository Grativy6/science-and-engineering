# All Five · run the bench

[Open the switch](All-Five.html) · [Proof and limits](argument.md)

Start with **Make Birch**, then **Invisible split**. Choose **Only Elm**. Switch just one path back to Birch. The sampled bit values stay the same.

## Replay

Use Python 3.11 or later with assertions enabled. These commands work in the project folder or an extracted copy of the portable kit.

```sh
python3 -B replay.py
python3 -B replay.py --all
```

The first checks the reference file hashes, expected counts, route decisions and recorded outcomes with the Python standard library. The full run also needs Icarus Verilog, vvp, Yosys and berkeley-abc. The recorded run used Icarus 12.0 and Yosys 0.33. The equivalence check expects the pinned logic simplification. Another optimizer may leave a more complicated expression for the same result. No process library is needed for these source checks.

For individual steps run the following commands.

```sh
python3 -B simulate.py
python3 -B compare.py
python3 -B formal.py
```

- [The switch and combined reader](all_five.sv) use the prior predictor and receiver. The kit includes their exact copies with codebook.py in baseline. In a checkout they come from the neighboring Every Handoff folder. [Pinned files](baseline.sha256).
- [Reference cases](trials.py) · [Counts](counts.json) · [Selector tests](test/route.sv) · [Complete reads](test/frames.sv)
- [Side-by-side trial](test/compare.sv) · [Results](comparison.json) · [Formal harness](test/proof.sv)

Counts use the order refused, accepted, reset. For each comparison row the columns hold B’s five-wire mask, XOR damage to the refusal byte, raw mark, qualified byte, then serials for the blind reader, protected reader, misplaced observation and disturbed internal byte. Serials are decimal strings. A missing serial is null. Indices in Python start at zero. The viewer labels the first mark 1.
