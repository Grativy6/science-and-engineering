# On the Die

[**Compare the replies**](On-the-Die.html) · [Replay an approval](On-the-Die.html#replay) · [Design](design.md) · [Synthetic source kit](On-the-Die-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang requested the public part of this study. Hearthline Engineering prepared a synthetic verification experiment after [Your Key](../your-key/README.md).

[Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/on-the-die/On-the-Die.html) · [Download the standalone kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/on-the-die/On-the-Die-Source.zip). The experiment uses only ephemeral test credentials. No physical key or owner profile is required.

## Try these controls

- **Fresh review** uses a new synthetic credential and an eligible decision. Watch 10 followed by 00. The lamp grant is always zero.
- **Spend instead** asks PECAN to use a review response for a different operation. The ROM rejects the command.
- **Signed change** presents a response for a different statement. The locally computed challenge no longer matches.
- **Replay** still has a valid signature. The local use record blocks another review.
- **No local check** leaves out independent confirmation. **Last veto** cancels review at the last possible decision edge.
- **Change the label** changes only what the motherboard displays. The chip has no observation of that text.

## How much work?

The digital model runs a small RV32IM-subset core alongside the existing Ember CPU and PECAN gate. The ROM contains 21,472 bytes of firmware, including BearSSL. The deepest observed stack pointer was 3,440 bytes below its initial value. Fourteen of the 35 synthetic cases passed the verification profile. Only three allowed a first review. No case allowed a second review or a spend.

The clocked verifier receives bytes and local controls. It computes its own challenge, checks a narrow WebAuthn envelope and executes SHA-256 and P-256 verification. No host-supplied signature verdict enters the circuit. [Bench records](records/README.md) · [Source replay](guide.md).

## Unresolved

The machine can refuse substitutions to the signed action. It cannot establish what a person saw on an untrusted monitor. An independent trusted display and confirmation path are still required. This prototype models the trusted inputs. It does not implement secure enrollment, durable one-use state across power loss, physical silicon, routing or real-time performance.
