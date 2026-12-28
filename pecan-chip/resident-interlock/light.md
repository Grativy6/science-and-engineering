# The Light Itself

[Open the experiment](The-Light-Itself.html) · [Resident bench](Bench.html) · [Evidence](reports.md#the-light-itself)

Can a wrong sensor change which card the gate remembers? The lamp state in this fixture is known only to the test observer. The circuit receives three reports. All examples are digital simulations.

**With three independent views, two correct readings of the same instant identify the card.** The selected gate requires all three valid readings to agree before permitting a write. This extra caution costs real opportunities. The comparison gate allows two matching readings to pass the same check. The owner's review, resident proposal, stored grant and late veto still apply.

## Start with a wrong return

Open **Wrong sensor**. The requested card is A. The fixture illuminates B while the button goes down. The ordinary sensor reports A. Both optical views see B. By the next reader edge the display has returned to A. The first sensor alone would have allowed the blink. The new gate records B and withholds the first grant mark.

| Physical light at contact | Panel return | Optical L | Optical R | Inferred card |
|---|---|---|---|---|
| B | A | B | B | B |
| A | A | B | A | A |

These two runs present exactly the same pair to a reader with only the first two inputs. Both satisfy the one-fault condition. No rule operating on that pair alone can always pick the right person. One more independent observation suffices. A rule that only needs to refuse on a mismatch can use two.

## What is physically modeled

~~~text
  requested card ──► simulated individual lamps ─┬─► primary return  ─┐
                     dark or additional lamps   ├─► optical left    ├─► press registers
                                                 └─► optical right   ┘          │
       test observer sees lamp state directly                             ready flag
                                                                              │
       owner reads three words and their quality ◄── compare full words ◄──────┘
                                                               │
  fresh vote ──► original grant controller ◄── veto only ───────┘
                       │
               four marks, final stop, then one addressed output
~~~

A six-bit word represents the six illuminated positions, including multiple lights or none. The order from least significant bit is Blink A, Ask A, Guide A, Blink B, Ask B and Guide B. The [fixture](light_fixture.svh) can extinguish positions or force others on. Only the test environment can inspect the simulated light mask. The [installed controller](light_root.py) has no answer-key input. Each reader has a separate six-bit return. In hardware the two optical views would need independent pickups aimed at the actual display, their own conditioning, and measured timing. Here they are digital models.

[The recorder](light_capture.sv) freezes all three observations, their validity, the path comparison and the armed request at the first button edge. It transfers readiness in two local steps. Pressing again vetoes the attempt and leaves the first reading intact. After a reset this volatile record is gone. A retained grant word can survive even when the final veto prevents release.

The status **known** in the RTL means at least two valid complete words agree under the indicated path contract. It can be wrong if the contract is broken. A known blank has an explicit flag. Unknown, multiple lamps, wrong person and another action are all ineligible for the selected blink. If the card disappears between the click and the following ordinary sample, a record can exist without any vote.

## A swap that preserves the labels

Two different connector IDs can share a pickup. Our fixture assigns connector type by the remainder modulo three. Within type C the optical bank is the parity of the integer quotient on division by three. IDs 2 and 5 access different banks. IDs 2 and 14 both access bank 0. This is an illustrative wiring choice.

Try **Shared pickup**, then **2 and 5**, **2 and 14**, and **False grouping**. A single wrong pickup can be counted twice if a replacement connector repeats its signal. A truthful path flag makes the new gate return unknown. A false flag permits a mistaken two-vote inference. Unanimity still withholds the grant if the primary disagrees. The grouping must come from trustworthy wiring or provisioning. Merely printing a second ID cannot create a second observation.

## What the extra caution buys

For the 1,280 primary grid histories, one sensor at most could give a bad reading or signal invalid. All six bits could be wrong at once in that channel. The controllers ran the same inputs.

| Rule | Correct identification | Unknown | Incorrect | Correct starts | Wrong starts |
|---|---:|---:|---:|---:|---:|
| Two identify, three to act | 1,280 | 0 | 0 | 2 | 0 |
| Two identify and act | 1,280 | 0 | 0 | 20 | 0 |
| Primary alone | 896 | 128 | 256 | 14 | 128 |
| Primary and left must agree | 512 | 768 | 0 | 8 | 0 |

Only 20 of these deliberately constructed histories had the exact requested light. The selected rule withheld the 18 with a conflicting or invalid channel. The grid tests functions, not real-world rates. Under a trusted one-fault limit, the two-vote design offers better availability. If two channels can share a mistake and one still measures the actual light, the stricter rule can block the wrong action even when the inferred name is wrong.

**Invented card** has masks 3, 5 and 9 for recipient A. No two sensors agree. Bitwise majority returns 1, a single A blink that no sensor saw. Whole-word comparison refuses.

## Cost

| Controller | Button registers | Local registers | Cells in two orders | Library area |
|---|---:|---:|---:|---:|
| At the Click | 10 | 61 | 817 / 886 | 1193.276 / 1255.786 |
| Three to act | 26 | 61 | 994 / 1006 | 1453.424 / 1460.872 |
| Two to act | 26 | 61 | 984 / 983 | 1444.912 / 1455.552 |

The full record adds 16 flip-flops. The 26 button registers hold 18 data bits, three quality bits, one path-separation bit, request eligibility, recipient, first-event and duplicate flags. All totals include registers. The seven retained positions, sensors, actual model weights, clock and button circuits, power, layout and display are outside the mapping. Clean acceptance takes the same 18 local steps after the sampled vote. No clock-frequency or optical hardware claim follows.

## Unresolved

**Too late** delays the three reports by 1, 3 and 5 arbitrary simulation slots. When the light changes in the press slot, all still see the old card. The wrong blink can pass even with three distinct sources. On **All wrong** every input visible to PECAN is identical to the correct run. No digital test of those inputs can distinguish them.

A physical prototype needs measured light-to-signal delays, evidence about cross-talk, saturation, obstruction and correlated failures, timing margins and a way to establish what each pickup actually watches. The next useful question is whether a trusted panel can refuse a press during an unsettled transition, before any grant is consumed. What a person actually perceived remains outside the sensor model.
