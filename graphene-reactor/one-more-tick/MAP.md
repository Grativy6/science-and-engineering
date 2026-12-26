# One More Tick map

## Human notes

26 December 2026 · Christopher D. Pang proposed keeping the detector alive with a capacitor. Hearthline Engineering modeled its charge, the two-bank checkpoint and the first passing outage time.

## Routes

[Viewer](One-More-Tick.html) · [Math and measured inputs still needed](hold-up.md) · [Discharge](hold_up.py) · [Earliest cut](cut_window.py)

## Checks

Use Python 3.10 or newer from this folder with The Handoff and its neighboring studies installed in the checkout.

~~~sh
python -B hold_up.py --cap 100 --cut 1
python -B hold_up.py --check
python -B cut_window.py
~~~

The example interface uses cuts in ticks from 0 to 2, ms per pulse interval and nominal µF. The command defaults to 150 µF. The forward check compares 7,344 phase and cut cases, 13,770 boundary trials, 72 infeasible schedules and 512 torn payload cases. The inverse checks 1,088 comparisons across 252 profiles and a separate endpoint with an impossible wait stage.

## Unresolved

[Clock sensitivity](../drifting-tick/README.md) has its own study. The real supply path, recharge, signal and write envelope still need physical evidence.
