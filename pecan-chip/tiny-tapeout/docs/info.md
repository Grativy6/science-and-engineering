# PECAN receipt checker · 1×1

## How it works

PECAN stores the 128-bit turn challenge once. During each return frame it compares the next byte with the top byte and moves that stored byte to the back. After exactly sixteen shifts the original order has returned. Every mismatch is remembered for that frame. The original Same Socket state machine consumes the completed comparison along with the verified signer, claimed socket, target and five-bit report. The signal produced by the comparison is one bit. All 128 bits participate.

This is a synchronous exercise for a **trusted test fixture**. Identity, enrollment, verification results and owner control are supplied on ordinary pins. No signature verification, private key storage, analog measurement or durable grant storage is implemented. The lamp output is a logic indication. Do not use this demonstrator to authorize a real device.

## Pin protocol

Use the positive edge of clk. Keep ena high during a session. Hold rst_n low for at least one rising edge before starting. During that edge ui[0] supplies the restored enrollment, 0 for the original or 1 for its replacement. Releasing reset returns the exercise to a new volatile session. Disabling ena also resets the session. Keep inputs stable around the sample.

All eight bidirectional pads are inputs. They carry one payload byte per cycle. The eight dedicated ui pins are controls. Bits 2 through 0 give the operation. Bits 3, 4 and 5 respectively arm a turn, mark a manual release for checker testing, and offer a receipt during operation 3. Bit 6 cancels the session, bit 7 applies the owner-approved replacement. Both are checked on every active cycle. Neither command verifies its own authority.

| Operation | UIO data and action | Lower seven output bits, most significant first |
|---|---|---|
| 0 | Idle | frame error, current enrollment, open, complete, confirmed, B present, A present |
| 1 | One challenge byte, most significant byte first | Same as 0 |
| 2 | Four two-bit fields from high to low, target, verified identity, claimed socket, reported target | drive acknowledgment, writing, enrollment, four-bit controller phase |
| 3 | Apply the current event. Bits 7 and 6 are saved enrollment and history-valid, low five bits are evidence | open, complete, confirmed, previous history match, live identity match, replacement edge, accepted receipt |
| 4 | Inspect A | two-bit presence mask and five A bits |
| 5 | Inspect B | two-bit presence mask and five B bits |
| 6 | Inspect transport | frame error, challenge loaded, five-bit byte count |
| 7 | Original grant exercise. Bit 0 issues, bits 2..1 request slot 1 or 2, bit 3 blocks and bit 4 requests reopen | writing, two address bits and four volatile marks |

Output 7 is always the original controller’s lamp signal. All UIO enables and drive values are zero. Identities are 0 unknown, 1 old A, 2 new A and 3 B. Socket and target codes are 1 for A and 2 for B. Report 9 means the local driver and pickup both reported a pulse. Report 0 means quiet.

## How to test

One way to exercise only the receipt checker uses these hexadecimal control and data bytes. Start with reset and an original enrollment. Present exactly 16 control-01 bytes for a nonzero challenge. Use 02/40 to name A, 0B/00 to arm and 13/00 to simulate the release. This manual marker cannot turn on the lamp. Send the same 16 bytes using 01, then 02/55 and 23/09 for A. Repeat the challenge using 01, then 02/79 and 23/00 for B. Read 00/00. The result should be 0F. Flip a single bit in one returned challenge to see that reply refused. Give any unused pins zero. Use a fresh session for each new turn.

For a controller-generated release, replace the manual release with 07/00, 07/01, 07/00, 07/00, 07/02, then six 07/00 cycles. The lamp pulses for two cycles. This uses a volatile four-bit stand-in for four fully erased or written bytes, with a one-cycle ideal completion. The two grant slots belong to the old lamp exercise. The receipt checker records one turn per reset. They are separate demonstrations sharing a release pulse. Receipt matching never grants an action.

From the test directory, run `make test` with Icarus Verilog and make. There are 36,666 cycles including 5,856 full-byte checks, a check on both UIO buses throughout, the earlier handoffs, malformed frames, all single-bit differences and the grant path. A pass ends with `PASS 36666 cycles 5856 full-byte checks` in the result log.

## External hardware

Only a clocked digital test fixture is modeled. This package is a local experiment. A complete Tiny Tapeout build, precheck, timing across corners and independent layout verification remain before submission.
