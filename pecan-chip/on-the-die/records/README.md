# On the Die · synthetic checks

[Study](../README.md) · [Record map](MAP.md)

29 December 2026 · At Christopher D. Pang’s request Hearthline Engineering prepared a standalone processor and verifier simulation. The [35 cases](vectors.txt) contain only test results, with no user data, private input or live signature. [Fresh test credentials](fresh.txt) reproduced the outcomes. Cycle counts depend on the individual synthetic inputs.

The [bounded control check](bound.txt) feeds a fixed symbolic verdict after two wait cycles. It checks a tag scan and two review slots. Five altered controls each produced a discrepancy. The proof covers the surrounding gate. The cryptographic computation is exercised by executing the [ROM](rom.txt) in the clocked model.

## Unresolved

[Trust and physical limits](../design.md#unresolved) include the display and persistence of use across resets.
