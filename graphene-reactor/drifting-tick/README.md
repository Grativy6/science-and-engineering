# Drifting Tick

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/drifting-tick/Drifting-Tick.html) · [Derivation and limits](drift.md) · [Replay](MAP.md#checks)

The capacitor works. A chip can still save a wrong answer if its clock changes rate.

Open [Drifting-Tick.html](Drifting-Tick.html) in a browser. Start at **Early flip**. Switch between **Just inside** and **Just outside**. Now choose **Late flip · E** and **Same pair · M**. Both complete records agree, even though the real pulses differ. No choice of decoder can distinguish these two examples using those records alone.

Select **+1 ppm/V** to link the oscillator to a hypothetical falling supply. The screen uses floating point and fixes the first code from the independent replay. The [rational checks](drift.py) settle the close calls.

At the original noise limit and an illustrative 100 ms pulse interval, the old 21-group rule tolerates 73.267 ps early through 261.982 ps late. A different 21-group rule extends the early side to 485.747 ps. The result depends strongly on signal error. Tightening its bound from 0.053 to 0.05299 makes room for hundreds of nanoseconds. None of these are measured properties of a clock.

[One More Tick](../one-more-tick/README.md) · [Graphene Forge](../README.md)
