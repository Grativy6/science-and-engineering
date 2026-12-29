# An approval that the motherboard can carry

[Open the synthetic runs](On-the-Die.html) · [Reproduce them](guide.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering to verify a synthetic WebAuthn approval in a simulated PECAN chip and test what happens if its relay misdescribes the action. The design admits one operation, review of the amber blink. It provides no lamp grant.

## What the chip actually checks

The WebAuthn signature covers the authenticator data concatenated with the SHA-256 hash of the browser’s original client data bytes, as specified in the [WebAuthn verification procedure](https://www.w3.org/TR/webauthn-3/#sctn-verifying-assertion). The browser data carries the challenge. The key does not read the human sentence. Its involvement in the meaning of an action depends on the application’s binding of that challenge.

1. The chip gets the enrolled P-256 public point and expected fields through a protected input path. The relay has a distinct mailbox for the command, signed client data, authenticator data and DER signature. Both inputs freeze at start. The chip exposes no input accepting a host verdict.
2. In ROM the processor serializes the exact review-only statement using a restricted field order, fixed action, endpoint, resident tag, policy and no-execution marker. Other fields come from its protected input. It computes SHA-256, converts the challenge to unpadded base64url and constructs the expected client bytes. It requires an exact byte match and the original relying party, presence and user verification.
3. The processor hashes the received client bytes and the full signed input. It calls BearSSL’s [ASN.1 ECDSA verification implementation](https://www.bearssl.org/apidoc/bearssl__ec_8h.html) with P-256 and the protected public key. The CPU executes the arithmetic from the ROM. The simulation driver loads the initial inputs, steps the clock and reads outputs.
4. The hardware gate independently requires a current decision, local confirmation, an in-window clock, a valid counter policy, no prior use, no cancellation and no archive flag. The approval can enable only the first of two local OFFERs. A stop or loss of eligibility during the check is sticky. The final review edge rechecks eligibility.
5. The original Ember Core and PECAN then perform the 128-bit boot comparison and two six-edge turns. The local grant is wired low. Review and spend are different outputs. Every accepted test must produce 10 followed by 00. A held case produces 00 twice.

## Three different lies

| Claim or change | Observable at the chip | Result |
|---|---|---|
| Use this review response as a spend command | Command does not match the sole ROM operation | Refused |
| Supply an assertion for another action, model, target, origin, turn or ledger state | Expected client bytes differ | Refused |
| Supply a signature made with a different test credential | Signature fails against the protected key | Refused |
| Present an intact earlier response as current | The protected currentness, time or prior-use inputs disagree | Held even when the signature verifies |
| Change only the computer’s displayed words | All inputs to PECAN can stay identical | The chip cannot see the lie |

If two histories supply identical inputs to PECAN, the state machine cannot distinguish them from those inputs. The display button deliberately edits text that has no path to the chip. A trusted display must show the chip’s own action, target and scope before the owner confirms. The simulation models that independent confirmation as an input. It cannot prove what a person saw during a past ceremony. A compromised relay can still prevent delivery.

## Restricted interface

The ROM handles the exact four-field client form used here, with the expected origin on localhost, a decimal port, webauthn.get and crossOrigin false. It accepts only 37-byte authenticator data, flags 0x05, the SHA-256 hash of localhost, and an ES256 signature. Other WebAuthn formats, extensions, optional members or flag combinations may be valid elsewhere and still be refused here. The identity of the enrolled credential is provisioned separately. This is an assertion checker for a single enrolled credential. It does not implement enrollment or vendor attestation.

The memory offsets below are relative to each input bank, in bytes. Integers are little-endian except for the authenticator counter, read in its network order. All named digests are 32 bytes. The profile is fixed before the relay sends data.

| Protected bank | Offset |
|---|---|
| P-256 point X, Y | 0, 32 |
| Account, refusal, subject, ledger head | 64, 96, 128, 160 |
| Credential binding, nonce, random owner handle, instance | 192, 224, 256, 288 |
| Issue time, origin port, slot | 304, 308, 312 |

| Relay bank | Offset |
|---|---|
| Command, client length, authenticator length, signature length | 0, 4, 8, 12 |
| Browser bytes, authenticator bytes, signature bytes | 16, 176, 216 |

The single-cycle core implements the integer instructions used by this image, including low multiplication and unsigned high multiplication. It has a 32 KiB ROM, a 16 KiB stack RAM and two 512-byte read apertures. Firmware writes only stack RAM and a terminal result register. The test assumes ideal memory latency. The stack figure is the deepest observed stack pointer, not a bound on all inputs. The cycle count excludes loading and the later 140 Ember and PECAN edges.

## Unresolved

The checker trusts the enrolled key, hard-coded profile, local time, current slot, protected context, independent confirmation and prior-use state. The one-use latch lasts for this boot. Preventing reuse across power loss needs durable state outside this demonstration. There is no measured silicon area, timing closure, power, fault resistance or proof of an authentic display. The bounded logic proof treats the signature result as a stable symbolic decision. It does not certify the cryptographic library, the CPU implementation or every WebAuthn input.
