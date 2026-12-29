# At the Lamp

[Play with the stop](At-the-Lamp.html) · [Wait for Both](catchup.md) · [Verification](reports.md#at-the-lamp) · [Bench](Bench.html)

Can a final permission gate beside the lamp catch a stop on the very last tick?

**Yes, when the stop has reached the driver before the decisive edge.** If the contact opens after the edge, the circuit can shorten the electrical pulse. It cannot erase the part that already happened.

The important placement decision is where the stop becomes observable. The new circuit gives the driver a local contact. A distant change invisible to that contact still needs time to travel. This is a circuit simulation. We modeled the contact delay and connected the veto to the final lamp registers. There is no physical layout or measured lamp here.

## Three versions of the same withdrawal

Start with **Last tick**. A sticks high as the panel withdraws at 47. B is slow. The original two wires still read 10 and PECAN requests a blink. Four grant marks already exist. Change only what the lamp can observe.

| Case | What arrives at the lamp | Original request | New driver |
|---|---|---|---|
| Last tick | A local contact opens four steps before the edge | Blink | Stays dark |
| Panel only | No evidence beyond the original pair | Blink | High for 320 steps |
| Slow path | A copy of the stop arrives 36 steps after the edge | Blink | High for 36 steps |

One step is 1/320 of the modeled reader tick. The **last tick** fixture drives the source change four steps before sampling, in agreement with the previous lab. Choose **One step late**. The lamp output rises at step 0 and falls at +1. Select **Later sample**. The output is already low at +3. A log that recorded only this sample would miss a real transition.

## What the gate can do

~~~text
Resident + owner + card + spent grant
                  │
           Wait for Both
                  │ request and selected lamp
                  ▼
          lamp output register ──► driver pin
                  ▲
                  │ asynchronous clear
          contact still intact
            ▲              ▲
    qualified vote      local stop
       arms once       clears at once
~~~

[The outlet](atlamp_gate.sv) reuses the original two registered outputs. The vote arms one additional flip-flop only if the contact and supervision are healthy. A contact loss can clear the flip-flop and lamp registers between clock edges. Recovery alone cannot set the flip-flop. A fresh qualified vote would be needed. The old eligibility checks, selected recipient, timer and owner clears remain active. The local input cannot vote, alter the grant or choose a recipient.

The original reader already had a direct owner veto. The new contact is useful when a stop is available right at the actuator, separately from the panel’s report. A stop at the other end of a cable does not gain that property simply because its receiver is close to the lamp.

## Replaying the 24 misses

We matched all 224 earlier schedules from the moved-deadline sweep. Both recipients face all four single-wire faults, four delay masks and seven stop times. The old reader requests the same 24 blinks. In each comparison the new contact is assumed to see the same event after the stated additional delay. Every other input stays fixed.

| Additional contact delay | Reader requests | Driver starts | What changed |
|---:|---:|---:|---|
| 0 steps | 24 | 0 | The local observation reaches the gate before the edge. |
| 3 steps | 24 | 0 | The last stop still arrives one step early. |
| 5 steps | 24 | 8 | The stops in the final slot arrive one step late. |
| 40 steps | 24 | 24 | Even the extra path carries the old answer past the deadline. |

The last three source slots account for the 24 misses. With 40 steps of travel the surviving pulses last 4, 20 or 36 steps. With five steps of travel only the last group starts. Each of those pulses is one step long.

## Why remember a no?

Choose **Earlier interruption**. The stop ends before the decision. The live clear has already recovered. The extra bit remembers the interruption. Then choose **Relight**. The contact opens at +32 and returns at +64. The simple output mask hides an internal high. When the contact returns, the light comes back for a second start. Clearing the actual output register prevents that second rise.

| Circuit | Starts after a pre-edge stop, 284 trials | Second starts after a post-edge stop, 288 trials | Flip-flops | Mapped cells, two orders |
|---|---:|---:|---:|---:|
| Original | 284 | 0 | 107 | 1,112 / 1,145 |
| Mask after the register | 188 | 192 | 107 | 1,135 / 1,150 |
| Live clear at the register | 136 | 0 | 107 | 1,095 / 1,171 |
| Local memory and clear | **0** | **0** | **108** | 1,098 / 1,102 |

In the pre-edge column a start includes a masked output first becoming visible on recovery. In the post-edge column the original driver ignores the stop entirely and stays high for its normal pulse. The live and remembered clears shorten the pulse. For the remembered version 12 post-edge cases have a rise that the scheduled sample misses. A clean vote at 28 still starts at 47 and ends at 48. Digital cell counts vary with input order. No extra reader tick was added.

## Unresolved

Exact coincidence is outside this test. The nearest traces use arrival one step before and one step after the edge. No numerical result here sets a physical minimum pulse width or predicts optical visibility. A real circuit needs measured contact and driver delays, asynchronous clear timing, recovery and removal margins, bounce behavior and a defined response to a failed contact.

**Freeze** stops the clocks just after release. A local dropout can still clear the driver. **Clock stopped, no veto** leaves it high through the final observation at tick 59. A time bound independent of both that clock and the contact remains open. The upstream grant record also cannot certify how long the output was high. Only the bench observer has the complete transition trace.
