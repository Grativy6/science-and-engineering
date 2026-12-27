# Just the Messenger map

## Human notes

26 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the experiment using the public synthetic writer. The private model and earlier conversations are not required.

## Routes

- [Play](Just-the-Messenger.html) · [Guide](README.md) · [Scope and proof](design.md) · [Recorded pins](signals.json)
- [Controller and inbox](messenger.sv) · [Three-lane fixture](live_mail.sv) · [Model harness](live.cpp) · [Synthetic ROM adapter](mail_demo.cpp) · [Model runner](model.py)
- [Clocked control tests](replay_tb.sv) · [Replay runner](replay.py) · [Symbolic properties](properties.sv) · [Netlist and solver checks](proof.py) · [Shared helpers](common.py) · [Verification](verify_mail.py)
- [Earlier study](../the-last-copy/MAP.md) · [Ember Core](../MAP.md) · [PECAN](../../pecan-chip/MAP.md)

## Checks

Both approved lanes agree over 85,313,783 active writer clocks. The controls include 24 cut positions, 19 stop positions, 1,000 same-label turns and an intentional bridge from mail into the local port. All 158 board bits have a mailbox path. No such dependency reaches the protected controls in the modeled circuits. Temporal induction checks equality of paired protected histories. A separate approval check covers 48 samples.

## Unresolved

The result depends on independent protected inputs. Can a model read an untrusted message while keeping its influence out of the authorized decision?
