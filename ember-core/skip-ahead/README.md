# Skip Ahead · PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/skip-ahead/Skip-Ahead.html) · [Why the skips work](design.md) · [Synthetic results](results.json) · [Map](MAP.md)

How many impossible arrangements can a counter skip before it needs to inspect the next crate? The new circuit jumps over entire branches using the tray sizes, the spread of possible stock and the positions still available. It has no lookup memory or private inventory input. The owner word, code order, permissions and first eight arithmetic rules from [First Light](../first-light/README.md) stay intact.

| Measured clock ticks | 32-bit lab | 33-bit general |
| --- | ---: | ---: |
| Original crate search | 11,791,521 | 8,359,319 |
| New crate search | **242,199** | **332,309** |
| Original ready | 16,515,607 | 9,997,225 |
| New ready | **4,966,285** | **1,970,215** |
| First eligible reply | 4,966,294 | 1,970,224 |
| Whole startup reduction | 69.93% | 80.29% |

The measurements count simulated rising edges after reset. At a hypothetical 100 MHz, readiness would take about 49.66 ms or 19.70 ms. Physical time depends on the achievable clock rate. The extra logic makes that an open engineering question.

## Try it

1. Start at **6 · tray sizes 1 to 6**. The original family has 12,285 arrangements. The crate limit rules out 11,556. **Both ends** leaves 485.
2. Choose **Billing**. For the lab reader, none reaches the final test. Switch to **33 bits**. The same 485 arrangements are legitimate there because the general code uses a different admission rule.
3. Try **2 · tray sizes 1 to 2**. The remaining candidates still need a real comparison. A shortcut needs a reason to skip each group.
4. Compare the two readings of **62,053,906**. The word is a compact record interpreted by a particular circuit. See [One number, two meanings](design.md#one-number-two-meanings).

The interactive plot enumerates the old choices so the owner can see what disappeared. The simulated hardware generates only the remaining candidates. The chart groups distinct reasons for elimination. The circuit combines several of these tests on the same clock edge.

## Reproduce

Clone this repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). From this folder under Linux use Python 3.11 or newer, make, g++, Verilator 5.020 and Yosys 0.33. Keep the neighboring labs in place. The first command checks the player. The second also rebuilds and verifies the hardware results in temporary directories. Allow several minutes.

~~~sh
python3 -B verify_skip.py
python3 -B verify_skip.py --clock
~~~

For standalone SystemVerilog use `python3 -B assemble.py NEW_FOLDER` with a fresh path. The script verifies the prior scanner source, keeps its front end and connects [skip.sv](skip.sv) in place of the previous crate loop. It includes the original top level, selector, arming gate and recipe circuits. It generates no table of candidates.

## Unresolved

The 32-bit reader now spends most of its startup checking wide and narrow tray intervals. Can their impossible families also be rejected early? A second question is how much of the tick advantage remains after placement and timing closure.
