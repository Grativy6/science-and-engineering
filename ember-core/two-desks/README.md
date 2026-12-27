# Two Desks · Ember Core × PECAN

[**Download the interactive lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/two-desks/Two-Desks.html) · [Hardware and argument](design.md) · [Map](MAP.md)

An outside message can change the reader’s answer. Can it change the question that appears on a separate, authorized display?

The experiment uses two copies of the same inference circuit with independent state. One reads the mailbox. The other receives a locally selected instruction. PECAN connects to the local writer alone. A second gate with deliberately unsafe wiring shows the consequence of giving the reader the same grant.

## Try it

1. Keep the local input at **Quiet · 101**. Change the outside input to **ASK · 102**. The reader proposes a question. The display stays quiet.
2. Click **Inspect**. The review screen shows a category. Inspection grants nothing.
3. Select **Unsafe wiring**. The same outside input now spends permission. Switch back to **Two contexts**.
4. Choose **ASK · 102** locally. A question appears at the same clock with either letter.
5. Check the memory control below the display. The local cue is always 101. Carrying a prior reader history into that context can change its answer.

The viewer replays measured signals from a deliberately constructed synthetic model. No trained checkpoint, conversation archive or model download is required. The first four trials vary two inputs independently. The last two are explicit fault controls that prime the local context with preceding symbols. They demonstrate a possible mechanism, not a rate of behavior in trained models.

## Reproduce the lab

Download the [repository ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and run these commands in this folder. Python 3.11 or newer is sufficient for the first command. The second needs Verilator, make, a C++17 compiler, Icarus Verilog, vvp and Yosys on PATH. It can take several minutes on a CPU.

~~~sh
python3 -B verify_desks.py
python3 -B verify_desks.py --clock
~~~

The quick check reads the signals, compares the controls and checks the offline viewer. The full command runs six paired experiments again, verifies the gate protocol, walks the synthesized signal dependencies and repeats the paired proof.

## Unresolved

The inputs are short numerical sequences. The timing model assumes independent, ideal memory reads. A real shared processor needs its own isolation analysis. A useful next question is which narrowly defined facts could cross from the reader into local memory while keeping the sender’s instructions outside the authorized path.
