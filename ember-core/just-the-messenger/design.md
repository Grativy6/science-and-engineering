# A recording cannot stand in for a local event

[Replay](Just-the-Messenger.html) · [Gate](messenger.sv) · [Full writer connection](live_mail.sv) · [Evidence](MAP.md)

## What has authority

The protected side includes the local human panel, a one-turn PECAN controller, a dedicated connection from Ember’s local inference engine, the question matcher and the fixed display path. The only effect is one display of “Would you like a hint?” The intended topology places these connections inside a protected enclosure. The model’s weights, prompt, seed and arithmetic settings come from trusted local inputs. External ROM ports on the hardware fixture stand for those memories.

```text
         motherboard                       protected side
    retain any transcript                  local human panel
              │                                    │
    155-bit draft + controls ──► inbox             ▼
                                       Ember ──► PECAN ──► fixed card
    acknowledge or ignore ◄──── notice ◄────────────┘
```

The draft endpoint has memory and accepts arbitrary 155-bit words. The board can post, discard or acknowledge. It can see and retain the resulting data. The display sends an advisory, one-bit notice outward. An acknowledgment clears that notice alone. A receiver that ignores notices cannot stall the gate. Multiple notices may coalesce. There is no promise of a durable receipt.

The inbox never drives the model’s prompt, clock, memory, sampling, halt, reset, speaker connection or the panel. The sender cannot acquire authority by setting an opcode, replaying a label, echoing a notice or changing when it sends. The controller has no parser that turns an inbox item into a local action. It also has no remote execution mode.

## One permission

After reset the panel must be observed neutral with a quiet writer. Panel command 1 starts a local turn without approval. Command 2 creates a single volatile opportunity. A held control cannot restart after a reset. Commands while busy do not queue.

The [original port](../may-i-ask/ask_port.sv) and [PECAN dock](../../pecan-chip/the-last-word/dock_owner.sv) still check the complete local question, including STOP and a clean HALT. The trusted decoder sees G1 at the same fixed seat every time. There are no inbound bearer labels. The 16-bit seat word lives in volatile state inside this controller. On a qualified terminal decision the dock closes the opportunity, reads back the local retirement and produces at most one display pulse. The next decision requires another neutral panel and fresh approval.

A quiet or malformed end, cancellation, local fault or gate reset drops the temporary state. An interrupted question can be lost. The panel and writer must agree on the turn boundary. A continuing silent turn requires an explicit stop if HALT never arrives. This replaces the durable ticket policy for this one experimental route only.

## The property checked

Consider two runs with the same initial reset, clocks, panel signals, local writer events, stop and fault conditions. In each run let all 158 motherboard inputs vary independently on every clock. The protected states, execution requests, grant availability, spends and display pulses must be the same in both runs. Inbox and notice states are expressly allowed to differ.

**Why this includes indefinitely retained messages.** The two board histories may be any bit sequences. Sending a packet chosen from an arbitrarily long prior transcript is just one such sequence. A board with an unlimited memory cannot gain a causal connection by choosing its next bit more cleverly. The result states equality at every finite clock along such histories.

[Temporal induction](proof.py) uses the real gate netlist twice. Two hypothetical internal states can agree at their visible pins and still be poised for different later events. The check also compares the sequential bits in the protected dependency graph. An observation-only output exposes those bits in a temporary netlist. No logic reads it. From common reset, equality holds initially and is preserved by the sampled transition. This establishes the board-independence property without a fixed horizon.

A separate netlist walk traces all inputs of each cell, including memory addresses, data ports, register enables and reset. It checks both the gate and the integrated writer fixture. All 158 board bits can reach the untrusted side. No board bit reaches a protected output. A positive witness permits a real display while the two stored drafts differ.

This proof concerns the effect of board traffic. The separate [grant accounting check](properties.sv) is bounded to 48 samples and uses an symbol-by-symbol sequence check and an independent approval budget. It checks credit, exact local framing, spend, display and reset. A second witness reaches two displays under fresh approvals.

## Where the argument fails

The [negative control](replay_tb.sv) feeds an old draft to the live speaker pins. A gate that accepts the same observations for a recording and a real local request has no way to tell them apart. The replay consumes the open G1. This is why locally restamping a packet is insufficient.

The same concern applies upstream. If the board can choose a prompt, influence the writer’s instructions, switch arithmetic mode or set a trusted control, the two runs may no longer have equal protected inputs. In our own experiment merely changing rounding can change whether Ember asks. A data connection that silently changes the next local decision would invalidate this guarantee.

A stored message can reveal personal information or persuade a human. This design provides no confidentiality or protection against a person being misled. Availability, physical tampering, clock glitches, unmodeled buses, alternate display paths and other household actions remain outside this simulation.
