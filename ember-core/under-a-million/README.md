# Under a Million · Ember Core × PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/under-a-million/Under-a-Million.html) · [Arithmetic and circuit](design.md) · [Measured results](results.json) · [Map](MAP.md)

Can the two arithmetic readers wake up in fewer than a million ticks without a lookup table? Both passed with one arithmetic lane. Eight lanes put both below half a million.

| Reader | Tray Windows | One lane | Eight lanes | First possible reply with eight |
| --- | ---: | ---: | ---: | ---: |
| 32-bit lab | 1,321,778 | **951,877** | **480,712** | 480,721 |
| 33-bit general | 1,279,857 | **830,218** | **424,593** | 424,602 |

Readiness includes the reset-to-scan transition, the entire public scan, 420 private recovery ticks, the existing division and owner checks, and a neutral edge. Reset is sampled low at tick 0. With immediate owner approval the first public response is nine ticks after readiness. These are digital simulations.

## Try it

1. Choose the one-lane bars to see how close the two readers get to the one-million line. Switch to eight lanes. The number of retained bits is unchanged.
2. In **420 phases in one tick**, move the slider. The 32-bit reader packs more tightly, so the length of each phase varies. The 33-bit reader gives them equal space. Both compute the total arithmetically.
3. Select **Last phase** and compare the final legal base with its neighbor in the boundary test. In 32 bits the neighboring number starts the next group. In 33 bits it is still inside the previous group’s reserved space. The circuit rejects that position.
4. Choose **Word changed during replay**. Even briefly replacing the word after a private match prevents a usable boot.

The page shows recorded hardware timings and recalculates the 420 illustrated ranges. A physical clock has not been established. The simplest build uses one lane. I would evaluate it first for a small reader. The eight-lane version has more headroom if storage startup and other system work must also fit the budget.

## Replay

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Start in this folder with Python 3.11 or newer under Linux. The second command also needs make, g++, Verilator 5.020 and Yosys 0.33. Keep the neighboring labs in place and allow several minutes for the complete check.

~~~sh
python3 -B verify_million.py
python3 -B verify_million.py --clock
~~~

To export standalone SystemVerilog use `python3 -B linker.py NEW_FOLDER 8` or replace 8 with 1. Set the top-level first_light parameter BITS to 32 or 33. The linker retains the earlier tray, crate, authorization and stock logic. It adds the new scanning rules and one private recovery phase. It generates no catalog or earlier inventory data.

## Unresolved

What clock rates can the two lane counts achieve on a common physical target? How much of the eight-lane budget could a smaller number of lanes recover? The trust, atomic retention and enrollment assumptions from the previous labs still apply.
