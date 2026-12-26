# This Turn Only map

## Human notes

26 December 2026 · Christopher D. Pang requested publication of This Turn Only. Hearthline Engineering ported the tests to the same generated numbers used by the public Ember Core and PECAN demonstration.

## Routes

- [Viewer](This-Turn-Only.html) · [Guide](README.md) · [Argument](design.md) · [Prior grant policy](../may-i-ask/design.md)
- [Controller](turn_guard.sv) · [Three clocked docks](turn_trials.sv) · [ROM interface](turns.cpp) · [Two turns](two.cpp) · [Verilator runner](two.py)
- [All cuts](turn_tb.sv) · [Earlier policy control](prior_tb.sv) · [All words](word_tb.sv) · [Bounded property](turn_bound.sv) · [Check runner](turncheck.py)
- [Silent pause](gap_tb.sv) · [Gap runner](gap.py) · [Records](signals.json) · [Quick check and fresh execution](verify_turn.py)
- [Ember Core](../MAP.md) · [PECAN](../../pecan-chip/MAP.md)

## Checks

The two model runs used 85,313,783 active clocks. Separate fixtures covered 1,500 cuts across two ports, fifteen grant numbers, two replies and twenty-five boundaries. There were 1,408 trials with a remaining number, including 1,176 with an earlier released label. The gate also faced 294 altered label positions, 17 write delays, 21 stop positions, 65,536 candidate words and 51 delay controls. The solver checked 32 samples from reset and found a reachable display in a separate query.

The viewer reads recorded signals. Each step row gives controller phase, retained word, credit, live state and cumulative request, display and write counts. Each cut row gives the retained word, then the display count before reset, after an unapproved turn and after fresh approval. Model pin rows give powered, write, ready, live, credit, request and display masks, then the three words. Bit zero is dock A. These are separate simulated histories.

## Unresolved

Atomic storage, trusted label placement, effective reset and a single output path remain assumptions. The bounded checks do not prove arbitrary physical timing.
