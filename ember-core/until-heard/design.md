# Who can clear the withdrawal?

[Bench](README.md) · [RTL](mailbox.sv) · [Experiments](reports.md)

## Reserve before reading

The source writes a nonvolatile obligation before any permission can be exercised. The only evidence of an active exception to that obligation is volatile. This borrows the ordering of [This Turn Only](../this-turn-only/README.md). From [The Witness](../../pecan-chip/the-witness/README.md) we keep the distinction between retiring permission and knowing what happened outside.

W belongs to the sender. A belongs to PECAN. Each is a dedicated, directly readable retained byte. A write is visible as complete only after the target byte is durable. Commands can stall. While waiting, the controller reads the last durable value. Repeating the same level is idempotent. There is only one outstanding write and no delayed completion after recovery.

| Command | Action | Condition |
| --- | --- | --- |
| RESERVE | W → FF | The previous exchange returned to zero and the owner gave a fresh grant. |
| SIGN | A → FF | The reader is in reset and PECAN sampled quiet outputs on a prior rise. The outputs are still quiet. |
| DROP | W → 00 | PECAN’s receipt reads FF. |
| RETURN | A → 00 | The sender’s mark has cleared. |

PARK doubles as the recovery state. With both bytes empty it must sample the grant and stop controls low, and the reader quiet, before READY. A fresh grant moves READY to PREP. Only a verified FF in W and 00 in A with a surviving ticket allows FIRST. FIRST supplies the one launch pulse to the protected reader. RUN ends on cancellation or the original fixed deadline. A completed turn also needs closure. No ACK is a grant. A high grant held through a reboot does not restart anything.

A stop clears the ticket asynchronously and also enters the live veto path. The next rising edge moves the controller to PARK. The private signal that checks silence includes visible, held, answer data, write enable and old-reader enable. No motherboard acknowledgment pin exists. The controller accepts PECAN's directly read A. A separate service clock is unnecessary here. The two parties share a trusted clock and a common interlock that resets the reader and volatile controller if either supply fails.

The [integration](integrate_until.py) leaves the earlier sources untouched. It inserts this controller into temporary builds of the actual compact and general readers, adds its veto to Last Call and taps the existing saturated deadline internally. The service sequence begins before the reader's first rise. A grant sampled in READY causes a reservation write on the following rise, a readback check on the second and reader rise one on the third. A veto valid at the last sample can still suppress the answer. Once a response has been sampled by a recipient no receipt can take it back.

## Why interrupted cleanup is safe under the model

Assume a power cut can leave any mixture of the old and intended bits of the addressed byte. The other byte is untouched. Readback after power stabilizes is consistent. A cut cannot preserve a live ticket.

1. If reservation tears, no reader could have started under that reservation. Even one surviving W bit after reset requires closure. If every W bit remained zero, an unlaunched request can disappear.
2. After launch, W stays nonzero until A has durably reached FF. A crash or withdrawal invalidates the live exception. A partial A cannot satisfy the erase condition, so PECAN can repeat its observation and write.
3. If W tears on clearing, either a nonzero W still faces the same full ACK, or W has cleared and PECAN can retire A. A torn return to zero cannot be mistaken for initial permission because READY requires both bytes zero and a neutral observation.
4. There is no grant between DROP and RETURN. A retained receipt never crosses into a new grant under this sequencing. The modeled stop is level-based and coalesces repeated withdrawals for the same turn.

The model separately remembers fresh admission, an owed receipt and a previous quiet sample. It explores reachable transitions until no state is new, including further cuts after incomplete writes. The controller observes bytes only as empty, full or intermediate. Setting or clearing more bits of an intermediate byte can keep it intermediate or finish the write. This makes the three-class reduction exact for these controller decisions under the stated failure model. The separate compiled test uses all concrete byte pairs on cold boot.

Safety allows the system to remain closed while power, a write or a quiet sample is unavailable. After a final reset, with steady power, quiet output, a neutral panel and one-tick writes, PARK needs at most five service rises to reach READY. The slow case samples quiet, signs, clears W, clears A and samples neutral. An old high button intentionally delays readiness.

## Controls

The [control histories](scenes.py) remove pieces of this order. A design that writes only on stop can crash before writing any bit. Clearing W on a volatile sighting of silence leaves 00 and 00 after a cut, indistinguishable from idle. Starting another reservation before A returns to zero can turn the previous FF into an apparent receipt for a new notice. These controls expose loss of evidence. They do not by themselves establish a second answer.

## Unresolved

The bytes preserve an obligation, not a history of causes. A stop before reservation is durable may cancel an unstarted grant with no record. A separate persistent event log would be needed to count stops or distinguish an operator action from a crash. A fresh, local, trusted grant is required. Old messages cannot be safely treated as fresh electrical inputs.

The tests assume ideal reset and pulse capture, mutual exclusion of writes, trusted readback and no delayed writes from a previous power cycle. A real peripheral must establish durable completion before reporting success. Voltage thresholds, hold-up energy, minimum pulse width, metastability, reset recovery, endurance and correlated damage are unmeasured. A physically independent sender or a buffered link needs its own ordering and acknowledgment design.
