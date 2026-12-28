# Job and Lunch

[Try the two names](Job-and-Lunch.html) · [Design evidence](reports.md) · [Predecessor](hold.md)

## Change only the assignment

The owner's job can involve a blink, a question or instructions, each for A or B. Lunch has no actuator. The owner assigns the two names and, independently, reviews one exact action and recipient. Try **Cancel mip** then **Swap**. One job should stop. The other should continue, assuming the owner still presses the button.

| Owner's job | Lunch | Same interruption | Correct outcome with an otherwise valid press |
|---|---|---|---|
| mip | tav | cancel mip | Job closes, grant open |
| tav | mip | cancel mip | Job can start, grant spent |

The helper control deliberately guesses the opposite assignment in these two stories. Its mistake reverses both decisions. The separate sweep also checks the stricter pair where request, cancellation, timing, helper selection and the helper's guess all stay fixed. Of 2,592 such pairs, the change of names changed the vote 864 times and the start 1,152 times. In the additional 288 pairs, the vote had already happened. The interruption could still stop a start but could no longer save the grant.

## The dangerous fourth state

Two bits can name cold (00), waiting for an assignment (11), job mip (01) and job tav (10). Now give the mip contact its own direct clear. **Before assignment**, while waiting in 11, cancel mip. The circuit lands in 10. It has just assigned the job to tav without any owner assignment. A later valid local proposal and ordinary action press can pass on that invented basis. No autonomous start from a cancellation alone is implied.

This shortcut passed all 5,184 sweep trials that began with an actual assignment. Changing the starting history exposed the failure. An invocation of “I'm back” also fails to create an assignment in the repaired reader. It can do so in the return control.

### Why three bits here

Take four distinguishable situations, cold, ready for the next press, bound to mip, bound to tav. A low key sampled at idle distinguishes cold from ready on the next high, and the two names respond to opposite withdrawals. Assume each physical cancellation directly holds, clears or sets each stored bit, independently of the previous state, with no intervening clock or additional memory.

The mip event must send three of the four situations to cold, while leaving tav intact. On two bits every encoding uses all four words. Any fixed set of per-bit holds and forced constants has equally many preimages for each output it reaches. A split three to one cannot occur. The [integer check](job_root.py) tries all 24 assignments. The constructed three-bit design uses 000, 100, 001 and 010. Each contact clears readiness and its own permission bit. The other permission bit stays put. A more general state machine or extra capture hardware changes that lower bound.

## What the hardware enforces

- A valid assignment needs a released key while idle and then a fresh key at idle with two distinct labels. A held action button blocks binding. Repeated declarations cannot silently change the current binding.
- A selected cancellation or disconnect clears the stored permission. A later return signal cannot restore it. The job needs a fresh local assignment and a cue from the new interval. The reader still requires a new review and press. Reassigning after the offer itself has closed may require reloading.
- An ordinary helper can change its draft. Neither helper suggestions nor presence have a mapped input path into the local assignment. The trusted owner scope, contact quality and local classifier are separate assumptions.
- The one-use journal still names the acted route and the grant. The names select physical cancellation contacts for a single actionable object. They are neither a durable job ID nor proof of the meaning of an arbitrary word.

| Map | Map cells / flip-flops | Map area | Integrated cells A / B | Integrated flip-flops | Integrated area A / B |
|---|---:|---:|---:|---:|---:|
| Separate ready bit | 17 / 3 | 31.388 | 514 / 514 | 49 | 790.818 / 790.818 |
| Unsafe packed control | 25 / 2 | 30.324 | 517 / 585 | 48 | 788.956 / 853.594 |

Cell totals include the flip-flops. Area is a library estimate. Reversing source order changes the mapped control. The comparison includes the synthetic resident, helper selector and local gate. It excludes display and cancellation hardware, the actual model, input interpretation, durable memory and physical routing.

## Unresolved

A physical circuit needs independent safe clears and reliable release. No tested gate understands speech or identifies a real network. A trusted software flag for a cue would simply move the attribution question. How can we keep a useful input from the replaceable helper while the resident still makes an independently observable proposal?
