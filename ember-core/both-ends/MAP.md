# Both Ends map

## Human notes

28 December 2026 · On 27 December, Christopher D. Pang requested the eight-edge trial, an arithmetic improvement and publication of Both Ends. Hearthline Engineering implemented the controller, measurements and interactive bench. [Start](README.md) · [Viewer](Both-Ends.html) · [Design](design.md) · [Verification](reports.md)

## Routes

- [Export SystemVerilog](ends.py) uses the [Quarter Turn framework](../quarter-turn/quarter.py) and selected [Short Circuit arithmetic](../short-circuit/README.md).
- [Compile and verify](verify_both.py) · [Digital test driver](drive.py) · [Full address profile](measure.py) · [Recorded digital runs](replays.json)
- [Operator tests](scalar.py) and [scalar definitions](scalar.cpp) · [Direction and veto tests](pulse.py) and [compiled probes](pulse.cpp)
- [Synthesis](stage.py) · [Timing](timing.py) · [Break-even tests](rounds.py) · [Gate replay](logic.py) and [evaluator](logic.cpp) · [Retain reports](retain_runs.py)
- [Calculation](compare_runs.py) · [Comparison data](results.json) · [Viewer generator](page.py) and [template](player.html.in)

## Unresolved

The measurements cover the stated synthetic cases, available digital clocks and a typical reference library. Board-level operation and clock distribution remain open.
