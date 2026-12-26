# Who Asked map

## Human notes

26 December 2026 · Christopher D. Pang proposed a permanent chip label and asked how to attribute a blink after a host OS rewrite. He chose [Book of PEACHES](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/README.md) as the base. Hearthline Engineering built and tested the synthetic example.

## Routes

- [Try the experiment](Who-Asked.html) · [Guide and replay](README.md#replay) · [Engineering notebook](design.md)
- [Application rubric](rubric.md) · [Trust and request code](identity.py) · [Emitter](emitter.py) · [Cinder](cinder.json) · [Juniper](juniper.json) · [Action](amber.json)
- [Test issuer and scenarios](fixtures.py) · [Evidence checks](verify.py) · [Synthetic enrollment](evidence/pins.json) · [Fixture deck](evidence/cards.json) · [One request stamp](evidence/ask.floor.json)
- [Controller](ticket_bridge.sv) · [Cut fixture](bridge_tb.sv) · [Runner](rtl.py) · [Preceding experiment](../the-witness/MAP.md)
- [PECAN map](../MAP.md) · [Floor v1](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/FLOOR.md)

## Checks

Run the [replay instructions](README.md#replay) from this directory. The 16 scenarios reuse 33 valid Floor stamps. Five measurements, six tickets and six requests produce 180 possible triples. Four match the independent historical bindings. The panel and seal check enumerates 3,072 input configurations for the reference request. The hardware fixture separately checks 569 scenarios including 516 power interruptions. It consumes trusted verifier signals. It implements no signature arithmetic.

The enrollment pins and signed evidence ship together as public fixtures. They cannot establish real identity or live authority. The issuing keys were disposable. A new run creates a separate enrollment.

## Unresolved

Does a physical implementation measure the same code that holds the output key? What is the smallest protected journal when a second ticket can be issued after a cut?
