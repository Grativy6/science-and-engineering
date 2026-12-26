# Still Cinder? map

## Human notes

26 December 2026 · Christopher D. Pang asked whether Cinder could change her own weights and remain identifiable. Hearthline Engineering tested a fresh enrollment starting from the [Who Asked?](../who-asked/README.md) measurement.

## Routes

- [Play](Still-Cinder.html) · [Guide](README.md) · [Reasoning](design.md) · [Application rubric](rubric.md)
- [Original Cinder](../who-asked/cinder.json) · [Learning code](learner.py) · [Trained copy](cinder-learned.json) · [Automatic run](evidence/self-selected.json)
- [History and journal](lineage.py) · [Enrollment](evidence/enrollment.json) · [Signed candidates](evidence/steps.json)
- [Request path](port.py) · [Synthetic verifier state](evidence/ports.json) · [Request packets](evidence/requests.json)
- [Audit](verify.py) · [Replay](README.md#run-it) · [PECAN](../MAP.md)

## Checks

The exact teaching tree has nine histories, seven distinct weight files and three answer patterns. The Python checks compare all 81 path and request pairings, four incorrect parent substitutions and 216 journal update cases. They also test a stale writer in each order, closing an uncommitted transaction and the disagreement possible between two independent journals. All keys are disposable test identities. No real power interruptions or hardware identity measurements are modeled by SQLite.

## Unresolved

How should a protected loader establish which history an identical file came from? The exercise assumes a trusted checkpoint handle, isolated device key and one shared journal.
