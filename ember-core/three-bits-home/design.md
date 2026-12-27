# A packing rule and its only consumer

[Lab](README.md) · [Integrated model](home_lab.sv) · [Decoder and shelf](tray.sv) · [Recorded pins](signals.json)

## Input and memory

The public [Two Desks](../two-desks/README.md) fixture freezes a mailbox frame. Both the reader and the arithmetic learner see that frame. Its first five IDs encode DD/DD, the totals on two and three identical full trays. Decimal digits use IDs 18 through 27. Slash is 17 and the optional note begins with 1. The public example uses one final symbol, 101 for IDLE or 102 for ASK.

The only data pins from the learner to the home shelf hold an integer k from 0 to 7. For k in 1 through 7 a legal pair is exactly (2k, 3k). Invalid formats and inconsistent reports produce zero. Extra words can influence the reading circuit. The decoder never searches them for another count.

A protected capture command holds one candidate. Further letters cannot replace the preview. A separate save command requires a matching external count of 4k, or a separate unchecked fixture can accept a consistent report on its own. The preview is cleared after the choice. Only one retained word is written. It must read back correctly. The operator can discard a preview or forget a value. A reset loses uncommitted work. The implementation assumes an atomic, non-rollback cell.

| Report and note | Reader | Checked after reset | Unchecked after reset |
| --- | --- | --- | --- |
| 12/18 and ASK | ASK | 6 | 6 |
| 12/18 and IDLE | IDLE | 6 | 6 |
| 10/15 and ASK | ASK | Unknown | 5 |

The independent fixture supplies 24. A dishonest or unreliable local observation could still admit a wrong rule. Three retained bits are sufficient and necessary for these eight states. A one-peach request distinguishes all the known capacities by their spare places. Unknown has no numerical answer.

## A fresh problem

For local quantity n and known k the calculator returns the least integer t with t × k at least n, and t × k − n spare places. The solver checks the equality and the strict bound on spare places. A query cannot grant permission or drive the question card. Neither hidden state nor an outside instruction is a parameter.

The [signals](signals.json) contain five measured runs. Each run includes the input IDs, outputs, active clocks and three event triples for the local, unsafe and unapproved controls. Trace positions 4–7 give the initial candidate, preview, cleared input and checked write count. Positions 8–11 give checked and unchecked capacity before and after reset. For each quantity, the low eleven readback bits contain checked trays and spare places, eight bits and three bits respectively. The next eleven bits carry the unchecked result.

## Why a numeric field still needs limits

In two deliberate control runs, a decimal symbol precedes the same local cue 101. The [public ROM extension](demo.cpp) teaches one recurrent unit to retain the digit 5. Another reads that feature at 101. This is a synthetic counterexample. Replaying the output of each numerical prompt in the gate gives one display for 5 and none for 6. The useful assurance comes from limiting where the value goes.

## Scope of the argument

The [properties](properties.sv) check the decoder for all 155-bit inputs and the calculator for all capacities and quantities. A paired temporal induction check proves equal shelf behavior when the three-bit value agrees at local capture times and the initial conditions and local inputs agree. The messages can otherwise differ. A separate 32-sample query checks the write conditions. A positive witness requires two different successful writes.

The [dependency analysis](proof.py) checks for any path around the three-bit interface and any path from the reader or packing controls to the authorized writer and gate. This assumes independent trusted control and memory wiring. It does not establish physical isolation, truth of measurements, confidentiality of a sequence of reports or a general natural-language filter.
