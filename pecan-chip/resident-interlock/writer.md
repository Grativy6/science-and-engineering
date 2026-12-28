# One Borrowed Piece

[Open the comparison](One-Borrowed-Piece.html) · [Evidence and replay](reports.md) · [Earlier question detector](../../ember-core/may-i-ask/README.md)

## Human notes

The public test circuit recognizes the 12 symbols from [May I Ask?](../../ember-core/may-i-ask/README.md), followed by zero and a separate HALT. Six illustrations and 272 generated rows exercise the port without using a private writer, any text corpus or trained weights. The fixed card means “Would you like a hint?” A different action requires its own address.

## The two histories worth playing

**Old ending.** The writer has produced six pieces. Reload the identical resident. Supply the last seven pieces on a new launch. The dedicated gate rejects the incomplete reply. The leaking control joins two runs and spends the grant.

**Fresh restart.** Keep the same first six pieces and reload, then supply the whole correct answer. The dedicated gate accepts it after the person presses. The control kept the old prefix and fails.

Across 13 cut positions for two recipients, the control starts 26 old endings and loses 26 new answers. Both readers start 220 times across the full suite. Even the totals for submissions, approvals and silent retirements agree. The difference appears only in matched histories.

**Borrow one.** The display shows a bit change injected into a test ID. Under a shared selector the helper provides the correct ID. The detector sees a perfect question, even though the resident never completed it. The private circuit sees the altered piece. The helper can still change its draft. All 26 substitutions, including both STOP replacements, distinguish the designs.

**Switch person.** Change the local destination after launch. The private reader offers only the original address. The late control offers the other one. Both test households press on their actual displayed cards. This is a failure to bind the request at birth. The final button does not magically move to another card in this test.

## The smallest boundary demonstrated here

1. The loader isolates the synthetic action table, accepts the ordered local load and checks the device, enrolled image, fixed session and original G1 slot. A distinct assignment key binds the job and cancellation contact in [Job and Lunch](job.md).
2. The writer must be held in reset with quiet pins before a local turn. The launch selects one of two address rails. The relevant permission can clear that rail while the frame is in progress. The helper can update its own draft but cannot supply a resident ID.
3. The original question_frame consumes every resident piece, including STOP, then requires HALT without another valid piece or trap. Only that completion can supply the internal cue. A reset edge drains the writer's synchronous HALT, followed by a required idle check before preparation and presentation. The test changes the next recipient selection without changing the current address.
4. The private display must clear and show the exact action and recipient before a new press. The [owner ticket](hold.md) can stop the offer. The addressed retirement must complete in the modeled journal and be read back correctly on the last check. An independent late veto can suppress the action even after the grant is spent.

A stalled or malformed stream cannot open a new review on its own. This circuit has no timeout for inference. The one attempt ends in a terminal state until replacement or reset. A quiet or refused attempt here leaves an unspent slot available only after a new binding and fresh approval. It does not implement the older pre-spent [This Turn Only](../../ember-core/this-turn-only/README.md) contract.

## Costs and timing

| Circuit | Flip-flops | Total mapped cells A / B | Library area A / B |
|---|---:|---:|---:|
| Exact frame matcher alone | 5 | 62 / 62 | 87.514 / 87.514 |
| Reader with mixed input selector | 59 | 716 / 652 | 1057.350 / 984.200 |
| Dedicated input, original integration | 59 | 649 / 647 | 973.294 / 977.550 |
| Dedicated input, isolated clears | 59 | 642 / 658 | 975.688 / 984.732 |

The last row is my preferred design. It keeps the clocked report logic separate from the asynchronous stop. A and B change only file order. These are research-library estimates, with the matcher included in the reader totals. The complete model, protected weight memory, clocking, routing, display hardware, sensors and durable storage are outside these numbers.

The command sent to the internal review is always idle during write and verification. In the original integration a general-purpose check of that command still created structural paths from writer control, the action button, the assignment key and even the journal into asynchronous clears. That is a physical timing concern despite successful zero-delay tests. A [specialized wrapper](writer_isolate.py) removes only the redundant post-vote path. The proof compares the pins and tests the idle-command invariant. The gate audit checks the actual mapped connections. The general-purpose review keeps its check.

## Unresolved

Source attribution stops at the modeled private writer pins. These tests show the required order and isolation after that cut. An invented stream injected directly at those pins could look identical. The enrollment constants and table check do not authenticate the real weights. The hard next question is who controls the writer's prompt, recurrent state, memory routing and reset before it emits even the first ID. Physical reset safety, timeouts, a durable job identity and protection of the human controls also remain open.
