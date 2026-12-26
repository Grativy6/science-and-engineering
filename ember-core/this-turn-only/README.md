# This Turn Only

[**Download the experiment**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/this-turn-only/This-Turn-Only.html) · [How the grant ends](design.md) · [Trace map](MAP.md) · [Ember Core](../README.md)

Give a machine permission to ask one question **during this turn**. It stays quiet. Can the next request use that approval if the power fails just before the turn ends?

In this design the persistent record closes the grant number before the turn starts. A temporary ticket is all that can still spend it. A quiet HALT, a trusted end signal or a reset of the gate destroys the opportunity. The previous [May I Ask?](../may-i-ask/README.md) deliberately kept unused permission across turns.

## Play

1. Open the downloaded HTML file locally. Leave **Stays quiet** and **Before HALT** selected. Storage already shows G1 closed. The powered circuit still has one opportunity.
2. Press **Cut power**, then **Reboot & try asking**. The later request cannot use G1. A fresh approval works.
3. Try **Asks once** and **HALT**. Cut before the display edge, then after. Both cuts leave the same word behind. Only the observer can tell which test showed the card.
4. Move the pause slider. A late request can still succeed when a powered reader never learned that a turn ended.

## Replay the hardware

From this folder, run `python3 -B verify_turn.py` with Python 3.11 or newer. It checks the recorded results and viewer against the earlier public numerical experiment.

For a fresh run, clone or [download the whole repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Put Verilator, make, a C++17 compiler, Icarus Verilog, vvp and Yosys on PATH. Run the following from this folder.

```sh
python3 -B verify_turn.py --clock
```

The two runs use the same [synthetic ROM](../whole-model/rom.hpp), input 100 and seed 990593. Separate rounding produces IDLE. Fused rounding produces ASK. The second turn uses a fresh model reset. Each dock retains its word. These are controlled digital simulations with untrained weights. No external model or device is needed.

| Dock | First turn | Second turn | Questions shown |
| --- | --- | --- | ---: |
| A | Quiet HALT | No grant | 0 |
| B | Loses power just before HALT | No grant | 0 |
| C | Same cut | Fresh G2 | 1 |

The old controller showed one later question under its original persistent policy. A turn-scoped approval can be lost before delivery. This example refuses to issue a sixteenth grant in the same binding.

## Unresolved

How can a reader recycle the short grant numbers without allowing delayed messages to spend a later grant? What should happen when the writer loses power while the reader stays powered?
