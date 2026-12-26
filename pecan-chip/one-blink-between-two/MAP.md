# One Blink Between Two map

## Human notes

26 December 2026 · Christopher D. Pang asked to move the journal into the chip so two identical Cinders cannot spend one blink twice. Hearthline Engineering built and simulated this successor to [Still Cinder?](../still-cinder/README.md).

## Routes

- [Race the requests](One-Blink-Between-Two.html) · [Guide](README.md) · [Contract and proof](design.md)
- [Policy and storage model](journal.py) · [Finite audit](verify.py) · [Verified IDs](roster.svh)
- [Controller](one_journal.sv) · [Private memory boundary](pecan_owner.sv) · [Cut fixture](journal_tb.sv) · [Shared and split gates](owner_tb.sv) · [Run the digital checks](rtl.py)
- [PECAN](../MAP.md) · [Replay instructions](README.md#reproduce)

## Checks

The Python audit covers 540,000 combinations of commands, 60 distinct update forms and 36 reachable monitor states. The digital fixtures compare 3,753 policy vectors for each of four builds. The byte design exercises 61,440 write interruptions per interface. The atomic alternative checks 120 old-or-new outcomes per interface. The shared-owner test observes a single start even after retries. With independent copies of the grant, two simultaneous signals can overlap. Staggering the requests produced two separate rising edges on one ideal load.

| Input boundary | Atomic word | Two banks plus selector |
| --- | ---: | ---: |
| Full record IDs | 7,489 | 7,495 |
| Already verified internal slots | 429 | 435 |

These are generic controller cells under Yosys 0.33 with the included script. All four counts include 19 temporary flip-flops. The verifier, storage macro and physical load are outside these totals. The private memory stub is behavioral in simulation and a black box for integration.

## Unresolved

One trusted owner is essential. Actual power loss, memory behavior and isolation remain untested on hardware.
