# Last Call · PECAN

[**Try the reader**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/last-call/Last-Call.html) · [Circuit](last_call.sv) · [What was proved](design.md) · [Test record](reports.md) · [Map](MAP.md)

Ember asks how many peaches fit on a tray. The permitted answer is two. Withdraw permission on the last falling edge and restore it before the answer. The original reader says “two.” The new reader stays silent. Choose **Grant renewed** to change the grant on the decision edge while leaving every permission bit identical.

| First read from reset | Compact | General |
| --- | ---: | ---: |
| Answer on a clean turn, before and after | Rise 865 | Rise 852 |
| Possible samples through release, both edges | 1,729 | 1,703 |
| Brief permit losses suppressed by the original | 8 | 8 |
| Brief permit losses suppressed by Last Call | 1,729 | 1,703 |
| All seven kinds of veto, suppressed / injected | 12,103 / 12,103 | 11,921 / 11,921 |
| Unchanged answers and refusals preserved | 59 / 59 | 60 / 60 |

**The last rise counts.** The old reader already refuses a permit missing at the final rise. Last Call also checks for a revision at that rise, remembers earlier interruptions, and retires the attempt even if permission comes back. A later grant needs its own fresh start. An absent answer leaves the recipient pins silent. A normal policy refusal still has its own response.

**Try Between edges, then Hold a notice.** Both readers miss an unreported dip wholly between samples. If the trusted source holds the revision signal until the final sample, Last Call stops. Once the answer has left, a later veto cannot take it back.

## Cost and scope

The guard uses **19 volatile bits**. Ten count rising edges to a fixed deadline, seven hold initial permissions and two remember cancellations. The isolated mapping gives 95 and 94 standard cells. The readers retain one arithmetic lane, sixteen routes and their existing 192-byte guides. This experiment admits one read per trusted launch. It disables mutation and migration. It does not establish a production connection to Ember.

In a separate unplaced timing model of the guard and an answer register, an already formed rising veto needs about **136 ps compact** or **145 ps general** before the decision. This is a setup estimate inside the small test circuit. Source sensing, comparison, distribution, physical variation and a fresh full layout remain outside it. The clock rates from [On the Wire](../on-the-wire/README.md) belong to the earlier design.

## Replay

Open the downloaded HTML file offline. To check the recorded trials, extract the [whole repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) and run `python3 -B replay.py` from this directory. [Rebuild the readers, proof and timing probes](reports.md).

## Unresolved

How should an independent permission writer retain a pending change until PECAN acknowledges it, even across a reset? The source must prevent publication racing ahead of invalidation. A stopped local clock also needs an independent expiry mechanism if elapsed time matters.
