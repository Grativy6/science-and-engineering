# Your Key

[**Explore the six cases**](Your-Key.html) · [Download the standalone viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/your-key/Your-Key.html) · [Download the source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/your-key/Your-Key-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang requested the public portion of Your Key. Hearthline Engineering prepared this offline study of a single simulated decision from [Still No](../still-no/README.md).

**One review, zero spend.** The simulated owner previously refused an amber blink. After pairing a test credential, a separate user-verified response permits Ember to ask once. The next attempt stays closed. The public viewer never requests a credential or connects to any device.

## Follow the decision

| Case | Result |
|---|---|
| Pair | 00 · Hold remains in force |
| Approve | 10 · Review only |
| Ask again | 00 · Allowance consumed |
| Old reply | 00 · Refused |
| Changed scope | 00 · Refused |
| No report | 00 · Original hold preserved |

A 00 on this board means no new approval. A missing live report cannot prove what happened in the physical world. The hardware replay uses a closed slot for that case. The [design](design.md) explains the trust assumptions.

## Reproduce the public checks

Use Python 3.11 or later. The second command also requires Icarus Verilog and vvp.

```sh
python3 -B replay.py
python3 -B replay.py --all
```

The first checks the recorded decisions against the viewer. The second drives the original Ember Core and PECAN with those host controls and compares each review and spend result. The public replay checks the circuit response. It does not verify signatures or regenerate the owner decisions.

## Unresolved

The [private implementation’s synthetic test summaries](records/README.md) describe the virtual authenticator checks. Live enrollment, the owner panel, key material, signed replies and account data are excluded. This is a local simulation with no physical actuator.
