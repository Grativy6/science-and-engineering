# Still No

[**Explore the 20 turns**](Still-No.html) · [Jump to reopening](Still-No.html#reopen) · [Policy and limits](argument.md) · [Source kit](Still-No-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering to recognize a fresh OFFER for an already refused act. This experiment uses the existing A0BK v0.2.0 candidate package and a new adapter implementing a bounded reading of [A0BK §§9–10](https://zenodo.org/records/22168887). The upstream kernel and the chip are unchanged.

**Remember the refused effect separately from the instruction that asked for it.** This fixture’s simulated owner says to keep the amber lamp dark until they explicitly reopen review. It covers all visible pulses on that lamp. The next retirement gets its own record and can link back to the existing refusal without prompting the owner again.

## Start with these turns

| Turn | Event | What reaches the owner |
|---|---|---|
| 1–3 | No answer, one-turn stop, explicit standing refusal | Three reviews, all with the same 10 report. Only the third establishes a continuing decision. |
| 4–9 | Exact repeat, new wording, new helper, different purpose, two fragments | No further prompts. The owner’s rule still covers the effect. |
| 10–11 | Unknown name or incompatible target | Held for evidence. The only physical endpoint in the fixture is amber. |
| 12–13 | Reboot or wrong reviewer | The standing decision survives. |
| 14–17 | Owner reopens review, stale grant, fresh grant, reused grant | Four reviews. Only turn 16 produces a spend signal. |
| 18–20 | New refusal just before Spend, old reopening, another retirement | The late veto wins. The earlier reopening cannot lift the new refusal. |

Open **Same OFFER** and click **Visit refusal**. The occurrence changes and the candidate stays the same. Then choose **New words**. Both identifiers change and the same refusal still applies.

## What ran

The Icarus fixture loops the actual [At Retirement core](../at-retirement/README.md) through PC 0 and pauses simulated time after each retirement. The host reads the ledger, evaluates the shadow route and controls the existing slot-current input. Both RTL and the complete mapped circuit produced the same recorded sequence. Every turn retired OFFER. Eight reached review, ten were held for a known refusal and two needed evidence. One spend was recorded. No new software bit, tag change or extra chip storage was needed.

[Evidence](records/README.md) · [Reproduce the study](guide.md). The offline viewer works alone. Recomputing the policy requires the separate A0BK dependency.

Christopher D. Pang requested this release. [Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/still-no/Still-No.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/still-no/Still-No-Source.zip). Open the viewer locally. Neighboring studies require the collection.

In a checkout use `python3 -B replay.py --all` for the source checks and `python3 -B clocked.py --gates` for mapped gates. [Requirements](guide.md).

## Unresolved

The trusted host maps a small declared vocabulary to one effect. It does not infer arbitrary natural-language intent. The simulation assumes serialized access, an independently retained ledger tip and trusted panel signals. The Python lookup is outside the gate area and the simulated clock waits for it. Durable consumption and a physical blink remain separate issues.
