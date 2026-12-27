# The Eighth Turn · PECAN on a 13-bit timer

[**Play the offline experiment**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-eighth-turn/The-Eighth-Turn.html) · [How the count works](design.md) · [Evidence and replay](results.json) · [Map](MAP.md)

Both simulated readers wake up and can give an approved reply before tick **8,192**. Each reader uses one phase lane. A saved word picks one of eight routes by comparing it against seven fixed boundaries. The new circuit keeps the original word format, address order, and permission checks.

| Reader | [Four Paths](../four-paths/README.md) ready | Ready now | First approved reply | Ticks before 8,192 |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32 bits | 15,583 | **8,150** | **8,159** | 33 |
| General · 33 bits | 14,846 | **7,904** | **7,913** | 279 |

The last column measures the distance from the first reply to the limit. A reply on 8,192 would miss. Each run begins on the first rising edge after reset, with a valid protected word. A request arrives one tick after arming and permission remains in force.

## Try it

1. **Give it tick 17.** Two possible inventories both need one tray. At 16 private recovery ticks one reader stays silent. Switch to 17 and both reply. Full recovery lasts 1,368 ticks in the actual design.
2. **Compare the routes.** Pick General, then 110 and 111. They finish together, yet their internal paths differ. Switch to Listener to see the fixed schedule. The comparison uses the same controls and outward answers on both sides.
3. **Quiet or HOLD?** Pick the general aligned example. At 1,364 ticks it fails to recover. At 1,365 it recovers, processes the question, and withholds the count. The gate knows who owns the word.
4. **Try 16 routes, then 17.** The final panel asks whether the first reply could fit below 4,096 by dividing the same work more finely. General needs at least 17 routes under that assumption. Compact needs 20. These are arithmetic limits for a thought experiment.

The viewer contains the measured runs and the separate arithmetic calculation. It works offline without a toolchain.

## Replay

Use a clone or the [repository ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) with the neighboring experiments in place. From this directory, Python 3.11 or newer checks the stored evidence and embedded viewer. The full Linux run also uses make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes for the fifteen tests.

~~~sh
python3 -B verify_eight.py
python3 -B verify_eight.py --clock
~~~

The full run regenerates the results in temporary directories and checks them against [recorded data](results.json). It reads public reference fixtures from Four Paths and The Last Crate. The 7,936 individual reserved-prefix cold starts are included. The bound for a possible 4,096-tick successor is calculated separately from the measured eight-route results.

To export SystemVerilog, use `python3 -B eight.py 32 FRESH_FOLDER` or select 33. Set first_light BITS to the same value.

## Unresolved

The compact reader retains its existing [enrollment restriction](../no-catalog/corpus.hpp). Unknown inputs need preflight or the general format. The route and owner data must remain private. No physical clock rate, leakage bound or smallest possible circuit has been established.
