# Feedback

[Try the bench](Feedback.html) · [What the button does](review.md) · [Run record](reports.md)

## One mistaken bit can change the meaning of a press

Try **Wrong card**. PECAN holds Blink for A. The panel shows Guide A at the press. The card number travels as 011 and arrives as 001. The controller accepts the press, retires the grant and emits Blink for A. The controller wired directly to the same panel refuses.

Try **Protect it**. With an odd parity bit the sensor sends 1011. The same flip produces 1001, which is invalid. The grant remains unspent. The four-bit return identifies which of six cards, blank or conflict arrived. When a separate trusted copy of the command is already at the panel, the sensor can instead report blank (001), match (010) or other (100). Every one-bit alteration of a valid report is invalid. An invalid report withdraws panel health before the controller uses the reading.

Try **Last veto**. The person approved the right card, the journal write completed, then the report was damaged on verification. The lamp stays quiet and the grant stays spent. A new attempt requires a new grant. An indication after the registered start comes too late to recall it.

## Why four or three

In [the earlier fixture](surface_test.svh) the controller has already seen a blank. Supply one surface reading. Either press at the next sample with the correct card, or show the correct card with the button up once more before pressing. Keep the rest of the continuation identical. Here is what the direct reader does.

| Current sample | Press next | Wait once, then press |
|---|---|---|
| Matching card | Start | Start |
| Blank | Quiet | Start |
| Other card or conflict | Quiet | Quiet |

For a single fixed request, three classes have distinct futures. Across the six possible requests, a reporter without the command must also distinguish each of the six single cards. That brings the count to eight. [The measured continuations](reports.md) contain a separating future for each pair of classes.

Assume one settled word per sample, no other channel, a memoryless encoder, and exactly the healthy behavior above. If two classes share a word, the receiver loses one of those decisions. If their words are adjacent, choose the continuation where one must be quiet and the other must start. A single flipped bit can make the quiet history identical to the start history at the receiver. Pair all width-w words across any one bit. Only one word from each pair can be used for distinct classes. That leaves at most 2^(w−1) classes. Eight need at least four wires. Three need at least three. Both bounds are attained. A slower conversation or an added trusted signal changes the question.

## Cost of the return path

The sender and receiver were mapped independently to preserve their interface. The receiver includes the synthetic resident, loader, draft mux, review and gate. Every row has 46 flip-flops. A and B reverse the input file order. Area is a library estimate in the same units throughout.

| Return | Wires | Sender cells A / B | Combined cells A / B | Combined area A / B |
|---|---:|---:|---:|---:|
| Lights | 6 | 0 / 0 | 531 / 556 | 789.754 / 820.876 |
| Card | 3 | 19 / 20 | 567 / 572 | 822.738 / 832.048 |
| Comparison | 2 | 11 / 11 | 504 / 551 | 769.272 / 814.226 |
| Card with parity | 4 | 23 / 23 | 581 / 555 | 853.594 / 819.280 |
| One-hot status | 3 | 17 / 17 | 572 / 565 | 842.422 / 838.432 |

The area ordering of the two protected links reverses. I would carry the independent four-wire card forward unless a trusted reference already reaches the sensor. It removes one assumption for one extra return wire. These counts exclude the sensor, physical layout, the reference path, model weights and durable storage.

## Unresolved

**Old sample** shows the price of accepting a legal message from the wrong moment. A report from just one tick earlier can substitute for an honest reading. Two altered wires can also form a different valid word. The sampled proof allows at most one wrong return bit per edge and assumes an honest source, a settled signal and an intact button. It says nothing about the person's comprehension. An event-driven transient interrupted the simulated live ticket between edges. A physical implementation needs a settling contract and separate evidence about withdrawal timing. See the [two histories](reports.md).
