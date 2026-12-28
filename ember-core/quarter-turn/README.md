# Quarter Turn · one phase lane, two clock choices

[**Open the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/quarter-turn/Quarter-Turn.html) · [Design and arithmetic](design.md) · [Measured results](results.json) · [Map](MAP.md)

The four-phase configuration answered before tick **512** on both simulated readers. The original two-edge clock missed. The two designs use the same single lane, 16 address routes, saved-word formats, [192-byte guide](../pocket-guide/image.json) and rising-edge permission gate.

| Format | Private clock | Private steps | Ready tick | First reply | Full periods elapsed |
| --- | --- | ---: | ---: | ---: | ---: |
| Compact · 32 bits | Two edges | 1,882 | 943 | 952 | 951 |
| Compact · 32 bits | Four phases | 1,882 | 473 | **482** | 481 |
| General · 33 bits | Two edges | 1,866 | 935 | 944 | 943 |
| General · 33 bits | Four phases | 1,866 | 469 | **478** | 477 |

Launch is rise 1 of the primary clock I. The first immediate, continuously permitted request is included. Four phases require a second clock Q of the same frequency delayed by a quarter period. Its rising and falling edges add two private work opportunities per I period. Only a rise of I can issue the reply.

## Try it

1. Switch from **Shared deadline** to **Separate deadlines**. The old schedule with four phases lands at 516 on compact. The new schedule saves 136 private steps there and 63 on general.
2. Tap the four clock edges. One lane takes turns updating four banks of temporary state.
3. Select compact door **F**, section **2**. Its long scan leaves plenty of time because recovery takes just one step. Use **Find the limit**, then **One step short**. The owner needs the very last step.
4. Try **Last pass**, **First miss** and **No Q**. The delayed-clock experiment uses the shared deadline throughout.

## Cost

Synthesis counted 13,344 temporary register bits in two-edge compact and 26,464 in four-phase compact. General rose from 6,689 to 13,151. The ROM is still 192 bytes per format.

## Replay

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) with adjacent labs intact. From this directory, the first command checks the recorded results with Python 3.11 or newer. The second rebuilds the digital experiments under Linux with make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes.

~~~sh
python3 -B verify_quarter.py
python3 -B verify_quarter.py --clock
~~~

The full run compares ten fresh results with the recorded data. Reference fixtures come from Pocket Guide, Sixteen Doors and Both Edges. For a separate RTL export, run `python3 -B quarter.py 32 4 FRESH_FOLDER`. Select 33 for general and 2 for the two-edge clock. Match the first_light BITS parameter to your selected format. The four-phase version expects a second input clock delayed by one quarter period.

## Unresolved

The deadline is a primary-clock count with ideal digital edges. The work still exceeds 512 individual events. Realizable frequency, skew tolerance, reset timing, area, switching power and physical leakage need hardware work. A two-edge result below 512 is open beyond this scan architecture.
