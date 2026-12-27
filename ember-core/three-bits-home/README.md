# Three Bits Home · Ember Core × PECAN

[**Download the packing lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/three-bits-home/Three-Bits-Home.html) · [Study map](MAP.md) · [Hardware](tray.sv) · [Reasoning](design.md)

Two full trays contain twelve peaches. Three contain eighteen. Can the machine keep the packing rule and forget what the sender wanted it to do?

## Play

1. Switch between **ASK note** and **IDLE note**. The reader changes its output. The home shelf keeps 110, or six peaches per tray.
2. Try 17 peaches. Three trays leave one free place. Change the quantity to use the same rule on a new problem after a simulated restart.
3. Choose **False count**. A consistent report of five per tray fails the separate check against 24 peaches on four trays. Switch to **Trust report only** to see the consequence of accepting it.
4. In the unsafe control, a digit feeds the local writer instead of staying inside the calculator. The synthetic network was deliberately constructed so 5 and 6 lead to different decisions. The protected layout has no such route.

The page replays clocked signals. The 20M circuit uses synthetic, untrained weights. The structured report and four-tray check are illustrative. The numerical learner and planner are fixed hardware separate from the reader.

## Replay

Open the HTML file in a browser or [extract the full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) for the hardware. Run these commands in this folder. The first uses Python 3.11 or newer. The second needs Verilator, make, a C++17 compiler, Icarus Verilog, vvp and Yosys on PATH. It can take several CPU minutes.

~~~sh
python3 -B verify_home.py
python3 -B verify_home.py --clock
~~~

The full run checks three lessons, two unsafe controls, every quantity from 0 to 255, 672 interrupted replacements, the question gate, the three-bit boundary and equivalence of shelf histories with matching samples. The quick check verifies the stored record and the data embedded in the page.

## Unresolved

Can the same approach give a library of useful facts different permissions? The single shelf in this experiment feeds only the packing calculator.
