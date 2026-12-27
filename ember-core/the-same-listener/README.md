# The Same Listener · Ember Core × PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/the-same-listener/The-Same-Listener.html) · [Why it works](design.md) · [Saved results](results.json) · [Map](MAP.md)

Ember has already told someone that a tray holds three peaches and the order needs six trays. **16, 17 and 18** all fit. A new reader that pairs 18 with 19 would be relying on an impossible partner. If asked for trays again, only 18 would get “Held”. The refusal gives away the stock.

The new reader carries every possibility that fits the listener’s evidence. After the switch, asking about trays again gets the same answer for all three counts. Adding one peach moves all three possibilities together. This is deliberately conservative. A safe answer can repeat or follow from earlier information, but it must never help this listener eliminate an earlier possibility.

## Five cases to try

- **A telltale refusal.** Switch and ask for trays again. Add one peach. Ask again. A shared refusal now keeps all three histories possible.
- **Original 12 bits.** Two places and nine trays mean 17 or 18. The prior circuit can accept 17 as the lower member even though 17 is odd. Try both power cuts.
- **Two dates.** Three histories fit. Neither a single known capacity nor a fresh pair describes what the listener knows. Ask for capacity after transfer.
- **Spare places.** Zero and 255 both fill trays of three exactly. A count between them can leave space. One flag catches this exception.
- **Missed reply.** Capacity six was saved but never heard. The transfer combines every private branch consistent with the actual replies.

Choose **New experiment** to run the earlier reader first. For a two-date trial you can ask both before and after a delivery. Each new trial is independent. The owner sees private inventory, the listener’s public transcript and a teaching view of its implications.

## Reproduce

Clone this repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Run from this folder. The first two commands use Python 3.11 or newer and the earlier labs. The last command also needs Linux, make, g++ and Verilator 5.020. Give the complete run several minutes.

~~~sh
python3 -B replay.py old-pair.json
python3 -B verify_listener.py
python3 -B verify_listener.py --clock
~~~

### Owner log

[old-pair.json](old-pair.json), [two-dates.json](two-dates.json) and [uncertain.json](uncertain.json) are synthetic inputs. The importer prints a **private** proposed record, never a public receipt. The trusted owner supplies starting count, capacity and the amount actually added. The public log has an ordered list of pairs. Use an earlier question name and either the numeric answer word from [The Second Answer](../the-second-answer/design.md) or one of these outcomes.

| Outcome | Meaning |
| --- | --- |
| held | The recipient heard a refusal. |
| cancelled | No answer arrived and no update committed. |
| missed | The update committed but no answer arrived. |
| uncertain | No answer arrived and it is unknown whether the update committed. |

The delivery family accepts a single `arrival` paired with the announced size or `hidden`. Known amounts are one to three. Use zero for the private amount if no delivery happened. A complete record is required. The example field `complete` only models that precondition. A user-provided file cannot establish its own completeness, origin or permission to switch readers.

## Unresolved

The procedure assumes a trusted history, stable audience and sealed transfer. How small can the wider record get while still returning every answer already implied by what the listener knows? What should happen if two listeners exchange part of their histories?
