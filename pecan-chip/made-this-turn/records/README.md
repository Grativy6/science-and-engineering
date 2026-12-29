# Made This Turn · checks

[Study](../README.md) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang requested publication. Hearthline Engineering prepared the timing comparison, controls and digital evidence.

## What ran

[Source simulation](echo-rtl.txt) and [mapped gates](echo-gates.txt) agree on both full grids, 128 single-bit manifest disagreements per program, resets before all six edges, the 16 paired histories, 1,024 subsets of the ten possible delayed high samples and 37 delay bounds per program. Each grid is 64 test waveforms × 4 cues × 32 grant patterns × 13 currentness or veto schedules. The register has one proposal sample. Only the original program runs beside the previous four-edge listener. Prior-only and local-only results include invalidation and timing changes, so they are not counts of stale requests.

[Formal checks](proofs.txt) use 141 time points for reset, a complete boot and two consecutive turns of image 24. The independent specification matches all outputs. In a paired run only proposal samples outside capture can vary independently. The OR of all discrepancies reduces to zero. Reopening the line at delivery violates both checks. Omitting a manifest comparison, the resident check, the final live condition or a clean Open also gives a discrepancy.

[Host fixture](timed.txt) compares two retries against one allowance and checks eleven field changes on both paths. The fixture uses the earlier in-memory grant model. [Run the source tests](../guide.md) · [Mapped replay](../gates.py).

## Unresolved

The earlier [closed transport](../../../ember-core/the-last-copy/argument.md) and [local source](../../../ember-core/just-the-messenger/design.md) assumptions remain relevant. A held or aligned stale level passes at capture. No physical delay, durable atomic consumption or external effect has been verified.
