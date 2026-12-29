# Anyone Else? · pocket kit

[Play offline](Anyone-Else.html) · [Why it works](reasoning.md)

The story uses two isolated digital sources. Its test fixture combines copies of the signals by a logical AND. A silent port contributes all ones. The last light reports an objection. A live listener at each port remembers any disagreement and whether that port participated in only part of the frame. All data is synthetic. There is no connection to a device, grant or operating system.

**Try Blue alone and Add Amber.** Look at the first digit. Under **Half each**, change the handoff at digit 2 and then 3. In **Fold the name**, click through to three changes. Under **Trade two lights**, turn the last digit from 6 to 9 with the four-bit preset.

## Run the kit

Use Python 3.11 or newer. With Icarus Verilog and vvp on PATH run `python3 -B try_it.py`. Add `--proof` with Yosys on PATH to repeat the two symbolic tests. This source kit uses the original One Mask controller and simulated OTP model. Pre-recorded results are embedded in the viewer. The evidence folder, personal journal, mapped gates and links back to other labs belong to the local collection.

- `reader.sv` contains the new observation logic. Each port has its own listener. Clock a clear edge and then supply 32 samples, most significant digit first. Read the result after the 32nd sample. There is no automatic retry. The monitors have to remain powered for the whole frame.
- `twins_tb.sv` reads the fixtures and boots eight independent instances of One Mask. The fixture selects two participants to play each scene. It uses copies of controller outputs. Never connect ordinary driven output pins together.
- `flip_tb.sv` tests a separate synthetic desk with every pair of changed positions. The check for opposite halves in the fold is a host calculation and a separate symbolic test. The gate count for the streaming desk excludes it.
- `labels.py` ranks and un-ranks names satisfying the count and address rule. Run `python3 -B labels.py 3000000000000000000`. Use `python3 -B fold.py 3000000000000000000` for the opposite-halves rule. These are different factory label sets. Neither assigns a physical identity by itself.

Existing chips keep their earlier names. The new examples require separate factory assignments. The two earlier examples are used unchanged. A passing format test alone cannot prove uniqueness or origin.
