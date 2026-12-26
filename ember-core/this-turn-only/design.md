# Close the number first

[Guide](README.md) · [Gate](turn_guard.sv) · [Earlier question port](../may-i-ask/ask_port.sv) · [PECAN seat rule](../../pecan-chip/save-my-seat/seat_reader.sv)

## Two meanings of quiet

Imagine two senders. One pauses and resumes. The other finishes, but a request remains delayed in transit. If the reader sees the same initial grant, no boundary event and then the very same request, its entire observed history is identical in the two cases. A deterministic reader must make the same decision. Randomness also cannot guarantee opposite decisions from identical observations.

The reader therefore needs a reliable boundary, or a rule that defines the boundary itself. In this experiment a matching HALT completes the response. The protected sequencer can also assert `end_now` for a canceled or silent turn with no terminal message. Reset abandons the turn. The token STOP is part of the frame. It does not by itself establish a clean HALT. There is no implicit timeout.

## One persistent write

The chip uses the existing 16-bit word for seat index 1, slot 1, binding 1. Amber is the question route. Blue remains unchanged. The low five bits hold an even digit 2n counting closed grants. A new protected approval composes two existing seat operations in logic. Issue computes 2n + 1. Retirement computes 2n + 2. Only the closed result reaches persistent memory. The intermediate odd value is never published to the journal.

| Transition | Retained word | Temporary permission |
| --- | --- | --- |
| Before G1 | 0x1420 | None |
| Approval waiting for the write | 0x1420 | None |
| After the verified seal | 0x1422 | G1 can be activated |
| First turn live | 0x1422 | G1, one matching frame |
| Quiet HALT, cancel or reset | 0x1422 | None |
| Fresh approved turn | 0x1424 | G2, one matching frame |

This uses **zero extra persistent bits** within this seat format. It uses extra volatile control and a temporary seat word. Every approved turn consumes a number, even when silent. The final closed digit is 30. After fifteen approvals the implementation refuses another rather than reusing an old label. An unapproved turn can still run. An odd older journal value requires explicit migration outside this experiment.

## Which wires are trusted?

The protected sequencer sends one of three commands. Zero releases the panel. One opens a turn without permission. Two approves one question for a new turn. Three is invalid. A neutral sample is required after reboot and between decisions. Holding approve across reset cannot authorize another turn. Commands while busy do not queue.

The [live fixture](turn_trials.sv) captures a 21-bit label at the source before delivery. It carries the 8-bit reader fence and 13-bit seat, module, binding, route and grant ticket. A protected source must attach it before any buffering, including to HALT. The public matcher recognizes numbers 1 through 12 followed by 0 and a clean HALT. The model supplies token values, valid, halt and fault signals. It cannot relabel delayed input. This direct simulation assumes label integrity. A tag by itself cannot authenticate traffic.

The active turn owns a temporary seat word inside the existing PECAN question port. No independent reader can spend it. Matching input alone reaches that port. A valid ASK moves into the dock’s single closing transaction. Admission closes immediately. The dock verifies a volatile retirement before a single pulse can select its prewritten card. A quiet or invalid end clears the temporary word without pulsing. A fault, protected stop or changed reader suppresses output. The signal probes are test instruments.

## Power loss argument

Before the durable seal, no ticket has been exposed. If power fails during an atomic write, either the earlier even word survives, with no ticket ever issued, or the later even word survives and a number is lost. After verification the persistent word already forbids reuse. No reset path reconstructs the temporary grant. A restarted controller needs a new human decision. A delayed earlier label cannot match that new number. During an uninterrupted turn, the reader consumes at most one matching terminal event before admission closes.

This argument requires an exclusive serialized writer, truthful durable acknowledgment, old-or-new atomic recovery, no rollback or late writes, fresh protected commands, reliable frame labels and a reset that clears or isolates the permission circuit. If only the model loses power, the powered gate must also receive a trusted end signal. A silent gap alone does not close permission.

Once the number is sealed, a crash before the pulse and a crash after it can leave the exact same record. That record proves neither delivery nor the reason for retirement. The safe rule here is no automatic retry. The fixture's independent observer supplies the count seen in the viewer.

## Unresolved

How should a long-lived device replace the finite grant namespace? How should a trusted end signal cross independent power domains? Durable receipt of a physical display event and guaranteed resumption remain separate problems.
