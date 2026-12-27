# The Fork · PECAN on a 15-bit timer

[**Download the offline bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-fork/The-Fork.html) · [Timing and design](design.md) · [Measurements](results.json) · [Replay](#replay) · [Map](MAP.md)

Both one-lane readers arm and give the first immediately approved answer before tick 32,768. These are measured simulated rising edges from reset. The stored IDs and original order stay intact.

| Format | Previous ready | Ready | First reply | Reply margin below 32,768 |
| --- | ---: | ---: | ---: | ---: |
| 32-bit compact | 62,294 | **32,547** | 32,556 | 212 |
| 33-bit general | 64,815 | **31,812** | 31,821 | 947 |

## Try it

1. Choose **General** and **Reveal routes**. Look for the striped wait on the lower path. Both searches are given the same public time.
2. Choose **Cut one tick**. The upper route has reached its address total, yet the reader refuses it. Its final transition still matters.
3. In the boundary test switch between **First upper** and **First live upper**. The general format starts this range with 4,608 unused addresses. Compact starts with a live address.

## Replay

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Use Python 3.11 or newer from this folder under Linux. The complete check also needs make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes, particularly for the 4,608 cold starts in the general gap.

~~~sh
python3 -B verify_fork.py
python3 -B verify_fork.py --clock
~~~

The first command checks the recorded measurements and viewer. The second runs all eleven experiments. The earlier reader labs supply historical examples, while the two fresh route walks supply the addresses for the boundary and deadline checks.

## Export

Keep the adjacent labs in place. From this directory use `python3 -B lane.py 32 FRESH_FOLDER` or choose 33. Set the top module first_light BITS to the same width. The compiler calculates one fixed address split per format. No directory of saved words or group offsets is loaded. The unchanged enrollment assumptions from [Mirror Harvest](../mirror-harvest/README.md) and [Sunflower Step](../sunflower-step/README.md) still apply.

## Unresolved

Only the timing schedule is independent of the private branch. The internal path can expose which side of the split contains an owner. Keep route selection, matching and memory traffic private. Physical leakage, area and clock rate are unmeasured. Timings assume stable memory and neutral startup controls.
