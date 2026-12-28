# Until Heard · PECAN

[**Pull the power**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/until-heard/Until-Heard.html) · [Circuit](mailbox.sv) · [Design and limits](design.md) · [Evidence](reports.md) · [Map](MAP.md)

**A withdrawal needs zero new memory writes to stop an active read.** Before opening the turn, the sender stores a promise to close it. Only a live, temporary ticket keeps the reader running. A stop clears the ticket. So does failure of either supply. On recovery, the promise remains outstanding until PECAN acknowledges closure.

Open the bench at its initial power cut. The sender still has all eight bits set, shown as **FF**. PECAN has only written the middle four bits, shown as **3C**. Click **Restore power**, then advance. Watch which side clears first. Try **Cut twice** to lose power during the receipt and again while the sender is clearing its own record.

| Sender W | PECAN A | Meaning after restart |
| --- | --- | --- |
| FF | 00 | Keep the old reader closed and obtain a receipt. |
| FF | 3C | A partial receipt cannot clear the sender. Check closure again. |
| FF | FF | Closure is acknowledged. The sender may clear. |
| 00 | FF | Return the receipt to zero before reuse. |
| 00 | 00 | Wait for neutral controls and a fresh owner grant. |

The full receipt means **this turn cannot answer again**. The same record can follow a stop, a crash, or a completed answer. It cannot prove that a person pressed stop or that no previous reply escaped.

## What ran

Both complete two-edge [Last Call](../last-call/README.md) readers preserved all 119 earlier answers and policy holds. They suppressed all 3,432 sampled withdrawals and all 3,432 modeled between-edge pulses. Each reader faced 3,072 interrupted writes and three eight-cut trials, once for each supply choice. A newly approved turn after those cuts answered two. The standalone controller recovered safely from every one of the 65,536 byte pairs in the test model. [Recorded checks](reports.md)

The price is **two retained bytes and four completed byte writes per ordinary turn**. The isolated controller mapped to 67 standard cells including five volatile flip-flops. Storage, voltage supervisors, the existing reader and routing are additional. With one-tick writes, the first read starts three rising edges after a ready grant. Its own answer ticks remain 865 and 852. A stalled write can keep the reader closed indefinitely.

## Replay

Open the downloaded HTML file offline. Extract the [whole repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) for the scripts. In this folder run `python3 -B replay.py` to check the recorded results and regenerate the viewer in memory. [Full rebuild instructions](reports.md)

## Unresolved

The source latch is modeled with ideal asynchronous clear. It still needs a measured minimum pulse width, reset timing, a real persistence interface and power supervision. The bench covers a trusted local slot. Replayed acknowledgments over an untrusted bus and independent clock domains need separate designs.
