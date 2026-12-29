# The Fourth Handoff · source kit

[Try the relay](Fourth-Handoff.html) · [Logic and proof](argument.md)

The same folded serials remain on each modeled device. Only the outgoing check digits and the matching external decoder change. Use one protocol at both ends. A successful result names one of the contributors if one of two speakers supplies each whole digit and the order changes at most four times.

## Run in the extracted folder

Use Python 3.11 or newer with assertions enabled. No PDK is needed for these checks.

```sh
python3 -B codebook.py
python3 -B verify.py
python3 -B test_link.py
python3 -B formal.py
```

The first two use standard Python. The third compiles the digital sources with Icarus and vvp. The last uses Yosys and berkeley-abc for symbolic tests and three intentionally altered controls. Some older ABC versions use different diagnostic formatting. The checked versions are Yosys 0.33 and Icarus 12.

For a separate enumeration using ordinary C++17, run the following on Linux.

```sh
g++ -O2 -std=c++17 verify_digits.cpp -o ranks
./ranks > ranks.txt
python3 -B verify.py --compare ranks.txt
```

The checker compares every mask against independent binary ranks. Its first column is a 32-bit mask with the first printed digit at bit zero. The other two columns are ranks in units of four-bit symbols.

## Circuit interface

The sender top in project.sv is tt_um_pecan_wafer. The separate otp_model.sv is a behavioral read and programming model. The field interface cannot assign a name. At enrollment the first half stores a 63-bit serial and an even-parity bit. The second half stores the bitwise complement. A zero count and eight final marks occupy the last 16 cells. An arbitrary row outside that folded profile is rejected.

Keep Ember in reset. Clock one clearing edge with ui[7] low. Hold ena high and ui[7] high with reset low for 176 ticks and keep the restored enrollment on ui[0] stable. Data digits appear most significant first after ticks 144–175 on the low nibble, marked by uo[4]. Check the ready bit uo[5] at 176 and reject a failure on uo[6]. The reader takes a clearing edge, then 32 selected digit samples in order. It sees no speaker names, mask, boundary positions or counter of changes. The receiver’s serial output is meaningful only with accepted. The receiver uses receiver.sv plus fold_byte.sv. The sender already includes its own copy of fold_byte.sv, so compile them separately or include only one definition.

The reader.sv fixture from Anyone Else? provides an independent disagreement lamp for the separate overlap test. This is a logical combination of isolated data, never a physical connection between driven output pins. No real chip, memory or electrical interface is supplied.
