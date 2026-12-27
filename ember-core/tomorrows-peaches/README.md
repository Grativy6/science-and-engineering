# Tomorrow’s Peaches · Ember Core × PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/tomorrows-peaches/Tomorrows-Peaches.html) · [Design and argument](design.md) · [Saved results](results.json) · [Map](MAP.md)

Could a perfectly ordinary answer about today give away yesterday’s secret? Try **Ask PECAN** on the opening screen. Both listeners heard the same packing plan. Only the guard on the left checks what the listener can infer about both dates.

## One delivery

Yesterday there were three trays with one place left. The listener knows a delivery added one to three peaches. We know it added two. Telling the listener that trays hold six would reveal **yesterday’s 17** while still leaving **18, 19 or 20** possible today.

The two-date software model remembers which earlier and later inventories can coexist. It groups replies so even a refusal leaves multiple possible counts on each date. The complete graph has 110,893 states. To try an announced shipment, choose **New experiment**, ask for a packing report, deliver two with the amount announced, then ask for capacity. Both guards catch that version.

## Moving pair

For an ongoing stream of public changes, the simulated chip keeps two neighboring counts alive together. We can tell the truth when both counts give the same reply. The trusted owner can recover the exact stock from the saved word.

1. Select **Moving pair** and ask for trays. Both readers started with 17 peaches and a public capacity of six. The stock went up by one. On the right, a newly chosen partner causes a refusal that exposes the exact count. The left reader can still say three trays.
2. Reboot, add one more and ask for trays again. The left reader holds the answer because 18 peaches need three trays and 19 need four.
3. Try **Dispatch**. Both counts ship in two crates billed at four kilograms. Ember can give that answer.
4. Try a new trial starting at zero. A withdrawal would be impossible for at least one member. The proposed move is held. No physical inventory changes in this lab.

The comparisons use separate hypothetical listeners. Only the public transcripts belong to the listeners. The private counts, sets and 12-bit display are for the owner. Changing modes starts a separate trial. These modes make different assumptions about the initial audience and delivery size. Switching in mid-conversation could give away a count.

## Replay

Download the [repository ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) or clone the repository. Run from this folder. The first check recomputes the full two-date graph using Python 3.11 or newer. The other commands also need Linux, make, g++, Verilator 5.020 and Yosys 0.33. Allow several minutes for the circuit checks.

~~~sh
python3 -B verify_tomorrow.py
python3 -B verify_tomorrow.py --clock
python3 -B rolling.py --owner
~~~

In the terminal, accept 17 and 6, ask question 2, enter +1, reboot with R, and ask question 2 again. Confirm each proposed action with Y. Try another +1, then questions 2 and 6. Q ends the session. A new terminal process starts a separate experiment. It does not retain data between actual launches.

## Unresolved

The protection is deliberately narrow. A listener can still learn a range or a highly probable count. Earlier outside clues, undisclosed changes applied without the guard, and a physical delivery whose acknowledgment was lost all need separate treatment. The paired circuit can hold an otherwise valid move near a boundary. That trade is essential to this implementation.
