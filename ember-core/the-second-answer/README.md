# The Second Answer · Ember Core × PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-second-answer/The-Second-Answer.html) · [Design and argument](design.md) · [Experimental results](results.json) · [Map](MAP.md)

The listener knows a tray holds six peaches. Ember is allowed to calculate a packing plan. Sending **three trays with one place left** would reveal the exact count, because 3 × 6 − 1 = 17. Can she still be helpful?

## Try it

1. Open the page and press **Confirm & ask PECAN**. The listener receives “Held”. Change the question to **Trays only**. The listener can learn three trays, leaving 13 through 18 peaches possible. Try **Spare places** after a reboot.
2. Select **In reverse**. The full plan alone leaves 5, 8, 11, 14, 17 or 20 possible. Now it is the capacity that PECAN holds.
3. Select **Three clues**. The first two answers were useful. Whichever clue comes last would identify 17, even though any two are compatible with multiple counts.
4. Select **Empty tray**. A unique refusal for an empty order would announce zero. PECAN gives the same response for zero and for one through six peaches.
5. Select **After a refusal**. The first refusal rules out enough inventories that even saying “one tray” would identify a single peach. The second refusal narrows 148 possible counts to 147.
6. Start a **New experiment** with 17 and 6. Ask for **Capacity** with a cut **After saving**, then ask for **Trays only**. PECAN’s saved state covers six counts. The listener, who missed the capacity, still has seventeen. Reboot preserves the saved state. A new trial starts a separate imaginary audience.

The whole page is an owner’s teaching view. Only the named replies in the transcript belong to the recipient. No live service, recipient or device is connected. The offline viewer and compiled simulation use the same decision tables.

## What ran

The earlier [Lending Library](../lending-library/README.md) checks whether the owner authorizes each use. This study routes its arithmetic through one more gate before disclosure. It uses fixed questions and a simulated local owner. Ember’s model has no control over confirmation or memory. We checked the earlier synthetic Library trace’s plan and waybill, then clocked the Library controllers with scripted inputs for this experiment.

There are **4,117 reachable sets** of inventories, each represented by a 13-bit ID in this implementation. The compiled SystemVerilog bench matched all **346,157** compatible state, inventory and question combinations. Every visible outcome, including “Held”, leaves at least two distinct counts in the model. We also tried **4,165 power-cut scenarios** covering the first transaction of selected pairs of questions.

## Replay

Clone the repository or extract the [repository ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Run from this folder. The first check uses only Python 3.11 or newer. The chip run uses Verilator 5.020, make and g++ under Linux. The hardware check compiles a temporary interactive bench and compares the clocked decisions to the saved results. Each session represents a new hypothetical audience.

~~~sh
python3 -B verify_answer.py
python3 -B verify_answer.py --clock
python3 -B hardware.py --panel
~~~

In the owner panel, choose a number for the question. Y confirms, B cuts before the saved change, A cuts after the change but before delivery, R reboots from the proposal prompt and Q ends the trial. All seven uses are enabled here. The chip tests also exercise withdrawal. To regenerate the offline page, pass a fresh file path to [viewer.py](viewer.py).

## Unresolved

The claim is about one exact count for one frozen inventory and one shared audience. Outside clues, updates to the inventory, collusion across separate histories, hidden channels and a recipient’s best guess are open. Even two remaining counts could make a very lopsided bet.
