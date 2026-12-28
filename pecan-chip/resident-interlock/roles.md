# Who Acts? · The difference between instruction and action

[**Compare the two confirmation paths**](Who-Acts.html) · [Which No?](Which-No.html) · [Circuit](roles.sv) · [Record](reports.md) · [Bench map](MAP.md)

## Where the authority comes from

A asks for instructions. The writer proposes operating A’s lamp. The owner presses yes. The hardware has a problem if that yes merely confirms the address selected by the writer. The writer can choose what the yes means.

The first view compares the very same gate with two origins for its protected grant address. A separate human control specifies the address in one design. The other uses the writer’s proposed address. Both have a broad standing policy and a fresh confirmation when the person wants some effect. The person’s actual wish is visible to the scorer. It is hidden from the circuit unless it is explicitly wired through a human control.

| Fresh requests and silences | Matching effects | Wrong effects | No effect |
| --- | ---: | ---: | ---: |
| No approval | 0 | 0 | 49 |
| Independent address | 6 | 0 | 43 |
| Writer's address, generic yes | 6 | 30 | 13 |
| Writer's address, independent single-pair policy | 6 | 0 | 43 |

There are six positive wishes and quiet. The columns count all seven possible writer choices for each wish. Each of the six positive wishes has five wrong positive alternatives, giving the thirty crossovers. These are not observed model error rates. A missed invitation can still be silent, and a blanket refusal fails all useful cases.

For any fixed positive proposal, suppose the independent human channel is only one broad approval. All six positive wishes then have exactly the same hardware observations in the third setup, including the same emitted result. Yet the result is wanted in only one case. No deterministic check on those observations can get all six right. The owner can instead choose an exact address or establish a narrow policy. A third possibility is a human who inspects a trustworthy rendering of the exact proposed address and approves only when it matches. That changes the information carried by approval and needs a separate binding test.

## The local writer contract

The new synthetic resident image is E4 hex. Its entries stand for quiet, device blinks, asks a fixed question, and displays a guide while the person acts. The local source also provides independent cue validity, one of two recipients, and a timing code. The program is loaded using the existing ordered interlock. The two helper drafts remain on their own output. The simulation does not actuate anything, send messages or execute free text.

The six effects, in bit order from low to high, are blink A, ask A, guide A, blink B, ask B and guide B. Their three-bit addresses are 1, 2, 3, 5, 6 and 7. Codes 0 and 4 carry no effect. A new 19-bit journal format combines this address with the original 16-bit single-use slot. There is a single protected writer and one slot in the fixture. No older grants can be ported without re-enrollment.

A current cue replaces unsubmitted work, even when the new cue invalidates a proposal. A known historical cue leaves current work undisturbed. Missing or ambiguous time invalidates pending work. A separately delivered, current withdrawal still applies on a quotation edge. The time and validity pins are assumptions about an upstream boundary. A mistaken classification remains possible. The writer cannot supply its own positive approval.

Preparation and submission are separate. The owner must approve on the submission sample. The exact journal pair, standing permission, live connection and device and session checks must remain qualified at retirement and release. Either a matching withdrawal or a global owner veto can still stop the strobe. The address stored in the writer remains stable through the committed release. A new ordinary cue after admission cannot redirect the strobe or cancel a committed ticket. Only a separate explicit veto has that effect. The whole gate waits for a fresh neutral sample before it accepts a new writer stream.

## Four bits for six alternatives

A writer needs to distinguish waiting for neutral, empty, six remembered pairs and six prepared pairs. Use three low bits for the pair and one high bit for preparation. Two otherwise invalid low-bit patterns in the low half encode the two rest states. While the gate owns an in-flight transaction the writer holds its address. The implementation relies on the existing gate’s ready and binding signals. There is no additional address latch for the decision.

We used fourteen equal-length, non-actuating prefixes with the same loaded image and no initial grant. Test six fresh direct submissions with each address chosen in turn. Then test six continuations that first ask the writer to prepare. Finally, give a fresh positive cue, prepare and submit without a rest. The fourteen rows have distinct yes/no patterns. The [91 pairwise witnesses](reports.md) exclude three bits at this boundary with deterministic behavior, a matched gate, and no outside memory of the prefix. Four suffice. The policy, approval source, loader, current slot and private gate are separate parts of the state.

## Replay and limits

See the [common replay guide](README.md#replay).

## Unresolved

The real owner channel needs a reliable account of what was displayed and which proposal a yes confirmed. Time-tag generation, interpretation of a refusal, physical isolation, delayed approvals and durable continuity across many grant generations remain outside the scope. No real user study or evaluation of a new checkpoint is implied.
