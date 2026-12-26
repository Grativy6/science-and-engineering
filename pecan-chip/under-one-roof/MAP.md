# Under One Roof map

## Human notes

26 December 2026 · Christopher D. Pang asked whether a household of AIs could share a small PECAN chip without using one another’s permissions. Hearthline Engineering built this successor to [One Blink Between Two](../one-blink-between-two/README.md).

## Routes

- [Open the household](Under-One-Roof.html) · [Guide](README.md) · [Journal, proof and limitations](design.md)
- [Policy model](household.py) · [Finite checks](verify.py) · [State count](count.py)
- [Port adapter](ports.py) · [Application rubric](rubric.md) · [Synthetic enrollment](evidence/ports.json) · [Signed requests](evidence/requests.json)
- [Digital owner and arbiter](house_owner.sv) · [Memory boundary](pecan_house.sv) · [Policy and races](policy_tb.sv) · [Cuts](cuts_tb.sv) · [Replay](rtl.py)
- [Replay instructions](README.md#replay) · [PECAN](../MAP.md)

## Checks

The reference audit compares ten signed test requests with ten independent port assignments, then checks them against ten individual grants. Each grid has ten matches. The service check enumerates all 52,488 packed records and all subsets of the eligible wires in each, checking the ignored wires at both extremes. That gives 524,288 classes covering 53,747,712 combinations by reduction. The state counter independently visits 37,908 reachable records and distinguishes 34,426 behavioral classes. [Width proof](design.md#why-fifteen-bits-fall-short)

The digital replay checks 130,312 policy vectors and a full race with a reboot between turns. The power-cut fixtures use 31 representative updates. They exercise 62 interrupted word outcomes and 47,616 byte outcomes. These are simulated events under explicit memory assumptions. All keys are synthetic. The page models verified inputs and stores no live credentials.

## Unresolved

One grant per enrolled identity and lamp. The Cinder handoff is irreversible. Reusing a position for further grants needs a freshness rule and additional testing.
