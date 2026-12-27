# Just the Messenger · Ember Core × PECAN

[**Download the interactive experiment**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/just-the-messenger/Just-the-Messenger.html) · [Wiring and proof](design.md) · [Gate and inbox](messenger.sv) · [Map](MAP.md)

The board kept an exact old request. The person gives the same fixed question a new, one-turn approval. Can the board spend it?

An untrusted mailbox can store an arbitrary packet and receive a notice when the display fires. Only a separate local writer can ask PECAN to use a live grant. This demonstration intentionally reuses the same internal G1 identity on every approved turn.

## Try it

1. In **Isolated inbox**, choose **Reset test** and **Replay old G1**. The message is available in the mailbox and the grant is still open.
2. Choose **Try live request**. The local request spends G1.
3. Switch to **Unsafe bridge**. The test harness now feeds the recording into the local writer pins. The wrong request wins. Both histories display one question.
4. In the lower panel, compare **Separate** and **Fused**. In each trial the same local writer feeds three isolated gate copies. Only the approved lanes can display the card.

The page uses measured synthetic signals. The earlier [public ROM](../whole-model/rom.hpp) generates a quiet response with separate rounding and the fixed ASK sequence with fused rounding. It has no training data. The two approved lanes agree on every active clock with and without mail.

## Run the checks

Open the HTML file offline or [extract the repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and run from this folder. The first command uses Python 3.11 or newer. The second also requires Verilator, make, a C++17 compiler, Icarus Verilog, vvp and Yosys. The solver can take several minutes.

~~~sh
python3 -B verify_mail.py
python3 -B verify_mail.py --clock
~~~

The quick check validates the packaged traces, the negative control and the viewer. Full execution rebuilds the three lanes, tests the gate, checks signal dependencies and repeats the solver queries. The two reachability tests use Yosys falsification queries. A counterexample to the claim that a requested witness is impossible is the expected positive result.

## Unresolved

What happens if the board can influence the local model’s input? The guarantee here relies on its prompt, memory, settings, panel and clock staying independent. This circuit has no automatic route from the inbox into model context. The experiment makes no claim of physical isolation or confidentiality.
