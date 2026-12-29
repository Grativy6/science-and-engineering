# The Third Handoff · source kit

[Try the viewer](Third-Handoff.html) · [Read the argument](argument.md)

The original Ember names stay in one-time memory. The trial changes their startup transmission and the matching receiver. Use the mixed profile at both endpoints. This version accepts valid folded storage rows only. It does not accept the arbitrary labels of earlier experiments. The stable OTP model is an input assumption. This kit is an offline hardware simulation.

## From this directory

Use Python 3.11 or newer, with assertions enabled.

```sh
python3 -B codebook.py
python3 -B verify.py
python3 -B test_link.py
python3 -B formal.py
```

The first two commands use standard Python. The third needs Icarus Verilog and vvp. The fourth needs Yosys and Berkeley ABC on PATH. The proof script works in a temporary directory, including the three intentionally changed controls. The included word format is public and deterministic. The checks do not establish origin.

The independent checker is standard C++17. Run `g++ -O2 -std=c++17 verify_digits.cpp -o ranks` and `./ranks > digit-ranks.txt`. It prints a speaker mask and two ranks for each of 9,984 possible orders. Bit zero selects the sender of the first digit.

## Interface

The trial chip source is `project.sv` with the behavioral `otp_model.sv`. It includes the same module as `fold_byte.sv`. When compiling the receiver separately, combine `receiver.sv` with `fold_byte.sv`. Do not define that module twice. The external receiver requires a clear edge and 32 sample edges, in order, then exposes a valid bit and the decoded serial. No handoff schedule enters it. Sample gaps leave its position unchanged.

The first 64 stored bits hold the public serial and even parity. The second 64 are their complement. The final 16 cells hold the old zero count and seal. During reset, clock one clearing edge with ui[7] low, then 176 enabled edges with ui[7] high. The first digit appears after edge 144, the last after 175. The changed format is valid only with the ready indication at 176. The fixture models the factory and a stable read. No permanent memory technology is supplied here.

The separate `reader.sv` and `test/chorus.sv` illustrate simultaneous replies, a different problem. Use only the isolated logical models. The included controller, receiver and identification checks cannot themselves certify that a particular device was the speaker.
