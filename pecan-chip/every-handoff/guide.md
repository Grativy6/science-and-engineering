# Every Handoff · portable kit

[Open the relay](Every-Handoff.html) · [Read the proof](argument.md)

Start with **The last mark**. Choose either whole speaker, then **Split wires**. Try **Every gap** and **Still Hazel**. Below the board, change the handoff count or enter your own pair of serials. The whole viewer works offline.

## Reproduce the checks

Use Python 3.11 or newer with assertions enabled. The first command needs no external libraries.

```sh
python3 -B verify.py
python3 -B verify.py --all
python3 -B test_link.py
python3 -B formal.py
```

The second command also uses g++ with C++17 to check all 33,554,432 speaker selections on each of two pairs. The third uses Icarus Verilog and vvp. The last uses Yosys and berkeley-abc. Temporary builds stay outside the kit. The source and tests run without a process design kit.

- [Reference](codebook.py) · [Saved statistics](checks.json) · [Proof](argument.md)
- [Sender](project.sv) · [Standalone predictor](next_mark.sv) · [Receiver](receiver.sv) · [Two-source fixture](fixtures.py)
- [Order checks](verify.py) · [Independent calculation](all_orders.cpp) · [Clocked tests](test_link.py) · [Symbolic comparisons](formal.py)

The sender already includes the predictor. Compile the standalone predictor with the separate receiver. Use one predictor definition in a combined design.

## Scope

The receiver consumes one aligned stream. Mark 25 cannot be split between two speakers. The separate four-bit construction is a software test. Digital simulation assumes a sealed memory model and a shared phase. No chips were manufactured.
