# Photo Finish map

## Human notes

28 December 2026 · Christopher D. Pang asked Hearthline Engineering to publish the clock comparison. [Results](README.md) · [Race viewer](Photo-Finish.html) · [Design](design.md) · [Evidence](reports.md)

## Routes

- [Compare the clocks](score.py) · [Measurements](results.json) · [Verify](verify_finish.py) · [Viewer builder](page.py) · [Template](player.html.in)
- [Paired control](paired.py) and [output](paired.json). The same [Both Ends generator](../both-ends/ends.py) supplies all six circuits.
- [Synthesis](stage.py) · [Equal-time controls and mapped replay](race.py) · [Earlier timing tools](../against-the-clock/MAP.md)
- [Eight-edge reference](../both-ends/reports.md) · [Earlier two-edge arithmetic](../short-circuit/README.md)

## Unresolved

The comparison uses pre-layout wire estimates at one typical corner. Device-level speed, clock quality and power remain open.
