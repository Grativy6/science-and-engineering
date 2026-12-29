# Anyone Else? · records

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published the [reader experiments](../README.md). [What was checked](README.md) · [Arguments and limits](../reasoning.md).

- [Boot rows](../otp.hex) · [Fixture generator](../specimens.py) · [Inputs](cases.json) · [Observed answers](samples.txt) · [Result comparison](../logic.py).
- [Counts](counts.json) · [Check them](../count.py) · [Per-pair results](swaps.txt.gz) · [Receiver mapping](mapping.json).
- [Handoff scenarios](fold.json) · [Generator](../mirror.py) · [Measured relay answers](relay.txt) · [Earlier replay](relay-check.txt).
- [Frame result](formal.txt) · [Two-change result](seam.txt) · [Live tests](../try_it.py). The portable kit includes the earlier digital chip source and behavioral memory needed by this test. The gate comparisons are preserved as records. Fresh source runs require Icarus and vvp, and the symbolic checks also require Yosys.

## Unresolved

These simulations require isolated digital samples and a listener that remains present through every change. They cannot identify physical duplicates sharing one name.
