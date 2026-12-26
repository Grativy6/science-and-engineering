# May I Ask?

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/may-i-ask/May-I-Ask.html) · [Circuit](ask_port.sv) · [How PECAN decides](design.md) · [Reproduce the runs](../README.md#run-the-checks)

One wire carries a request for a fixed question. A separate panel controls whether that question may appear. The model has no connection to the grant controls.

1. Choose **Split** and **Withdrawn**. The arithmetic modes disagree about whether to ask. Both displays stay blank.
2. Choose **Allow once**. Only the fused trial spends its grant. The other still has permission.
3. Drag the slider to HALT. Step through the journal write, readback and single display pulse.
4. Try **New seed**, **Ask** and **Quiet**. Changing the panel leaves every generated number unchanged.

The viewer replays five measured, synthetic token sequences. Each sequence feeds two isolated test docks with independent grant histories. Every trial starts afresh. There is no physical display attached. The diagram’s left side is test instrumentation.

## Result

The arithmetic can change whether a grant is **used**. It cannot issue one. An unused grant remains ready until it is spent, renewed, withdrawn or invalidated. A design that needs permission for just one particular exchange would need an additional rule for expiry.

[Ember Core](../README.md) · [PECAN](../../pecan-chip/README.md) · [Evidence map](../MAP.md)
