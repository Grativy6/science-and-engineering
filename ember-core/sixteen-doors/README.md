# Sixteen Doors · PECAN on a 12-bit timer

[**Open the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/sixteen-doors/Sixteen-Doors.html) · [Arithmetic and timing](design.md) · [Measurements](results.json) · [Map](MAP.md)

The two readers each use **one phase lane and exactly 16 private routes**. Both pass the strict 4,096-tick target in simulation, including an immediately approved reply.

| Reader | Previous wake-up | New wake-up | First approved reply | Distance to 4,096 |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32-bit saved word | 8,150 | **4,070** | **4,079** | **17** |
| General · 33-bit saved word | 7,904 | **3,944** | **3,953** | **143** |

A tick starts at the first rising edge after reset release. The request arrives on the first edge after arming, with uninterrupted permission. A delayed request or withdrawn permission changes the outcome. The 12 bits describe elapsed ticks. The saved identities keep all their original bits and addresses.

## Try the circuit

1. Start on compact **F**. That is its longest route. Try **8**, then switch to **Listener**. Different internal work fits the same public schedule.
2. Go to **Twelve ticks for a width**. Try **First width** and **Next width**, then **Find owner**. Choose a column to see which starts contribute. The 52nd width contains the saved word. The first and last owners match on the same private tick with different stocks.
3. Choose **General**, then the tray example in **What if we stop one tick early?** At 785 ticks the owner is missing. At 786 the owner returns and PECAN gives HOLD. The owner and permission checks are separate.
4. Select **Tick 17**. The old pair is still there. Recovering its second word takes a real seventeenth tick. This time the entire compact reader also beats its deadline by 17.

## What changed

[The Eighth Turn](../the-eighth-turn/design.md) showed that subdividing the same work with the same recovery time would need at least 20 compact routes and 17 general routes. We changed both costs. The long width search now counts by remainders. The tray search skips impossible shapes and preserves extra positions in the general format. Three opening rules each fit in one packet.

## Replay

Use a clone or [ZIP of the repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Keep the adjacent labs in place. From this directory, the first command checks the recorded measurements and offline viewer with Python 3.11 or later. The second also rebuilds both circuits under Linux with make, g++, Verilator 5.020 and Yosys 0.33.

~~~sh
python3 -B verify_doors.py
python3 -B verify_doors.py --clock
~~~

The full run compares thirteen fresh results with the recorded data, including 11,776 reserved cold starts, the original owner order, clocked arithmetic and paired traces. It uses published reference fixtures from The Eighth Turn and The Last Crate. Allow several minutes.

Use `python3 -B doors.py 32 FRESH_FOLDER` for a separate SystemVerilog export. Select 33 for the general reader. Set first_light BITS to match.

## Unresolved

A larger arithmetic circuit may take longer per tick. We have no physical frequency, energy, area or side-channel result. The selector, private work and owner data must stay inside the trusted boundary. Compact enrollment retains the [existing eligibility restriction](../no-catalog/corpus.hpp).
