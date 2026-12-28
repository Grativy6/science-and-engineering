# Short Circuit map

## Human notes

27 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the two-edge arithmetic comparison, scripts and gate results. [Start](README.md) · [Offline viewer](Short-Circuit.html) · [Design](design.md) · [Reports](reports.md)

## Routes

- [Verify](verify_short.py) · [Selected RTL export](export_pair.py) · [Comparison](compare.py) · [Timing results](results.json) · [Recorded tests](replays.json)
- [Constant-divisor trial](arithmetic.v) and [pilot mapping](direct.py) · [Bounded operations](narrow.py) → [reply path](quick.py) → [single-width replay](scaled.py) → [rank offsets](ranked.py)
- [Original circuits](../quarter-turn/quarter.py) · [Apply the test harness](replay.py) · [Single-width harness](final_replay.py) · [Arithmetic](bounds.py) · [Shape ranks](ranks.py)
- [Coarse synthesis](stage.py) · [Round frequencies](rates.py) · [Input and operator verification](verify.py) · [Survey](survey.json)
- [Page generator](page.py) · [Template](player.html.in)

## Unresolved

Target-device timing, end-to-end hardware behavior and the next tick target remain open.
