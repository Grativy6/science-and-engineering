# A Little Static · portable replay

[Try the experiment](A-Little-Static.html) · [Read the argument](argument.md)

Start at **Hidden crossing**. Switch from **The Far End** to **Shift A** without moving the slider. Press the minus button once. Try **Same bit**. The top slider sets one signed integer error. The lower slider sets a standard deviation for a separate experiment with random noise.

## Run in the extracted kit or project folder

Use Python 3.11 or newer with assertions enabled. The first command needs only the standard library. The second adds Icarus Verilog with vvp, Yosys and berkeley-abc.

```sh
python3 -B replay.py
python3 -B replay.py --all
```

Run individual stages with the following commands.

```sh
python3 -B margins.py
python3 -B noise.py
python3 -B simulate.py
python3 -B formal.py
```

- [Window search](margins.py) · [Gaussian model and fixed-seed check](noise.py)
- [Two alternative samplers](spacing.sv) · [Earlier dependency digests](baseline.sha256)
- [Frame generator](trials.py) · [Clocked fixture](test/wave.sv) · [Symbolic checks](test/proof.sv) · [Results](traces.json)

The portable kit carries the earlier codebook, switch, predictor, receiver and level decoder under baseline. A full checkout uses their original locations. The three columns of accept counts in each group follow the total number of trials. They correspond to the original, Shift A and Separate ports. Interval data is indexed by layout, arriving symbol, expected symbol. Each list gives all accepted signed offsets in the tested range. The order of the symbols is A0, A1, B0, B1.

Digital trials assume synchronized, matched source drivers and an intact protected reference. They use synthetic sensor readings and do not require any physical equipment.
