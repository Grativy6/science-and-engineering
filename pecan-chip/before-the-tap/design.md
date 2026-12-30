# Before the Tap · where does the text come from?

The desk computer says “Turn on the amber lamp.” PECAN shows **ALLOW ONE REVIEW** and **NO BLINK / NO SPEND**. Which one does the key authorize?

For this experiment the only supported decision lets Ember ask once about the desk's amber lamp. The lamp grant is wired low. The motherboard has no path to supply the panel text. A real user who sees a disagreement can cancel.

## One request, two uses

1. A trusted source loads 79 ordered words and seals them. The simulated RV32 core draws from that frozen bank. The action, endpoint, scope and model are fixed in firmware. The display includes the resident tag, exact turn, expiration time of day in UTC, full account and standing refusal digests, and local origin port. The freshness window is 120 seconds. Slot and expiry remain live checks.
2. [Preview firmware](preview.c) writes 512 character cells and the 32-byte challenge to a private port. The challenge is the hash of the canonical statement. The screen is a fixed human summary. The nonce, credential, instance, owner, subject and ledger tip remain bound in the statement without being printed as extra fields. The account and refusal hashes need a trustworthy association to mean anything to a person.
3. [The scan circuit](screen.sv) reads the glyph ROM and emits 192 × 128 monochrome pixels. Every pixel needs a matching sampled return, including pixel 24,576. Blank cells under the double-size text must be spaces. The receipt must stay low through the final pixel, then rise and stay high. A missing receipt keeps the decision closed.
4. [The button circuit](consent.sv) requires three refresh strobes, a subsequent released button and then a fresh press. Only then does [the board](before_tap.sv) expose the challenge. An early reply or an attempted rewrite aborts. Three strobes are a sequence check. Real reading time depends on trustworthy refresh timing and the person.
5. After 80 ordered reply words the same CPU resumes, rebuilds the expected challenge and checks the narrow localhost assertion profile from On the Die, including ES256. [WebAuthn assertion verification](https://www.w3.org/TR/webauthn-3/#sctn-verifying-assertion) covers authenticator data and the client data hash. The key has no direct observation of these pixels. The separate local button connects the panel decision to release of this challenge.
6. The resident must still request review. Stop, panel loss and expiration can each block it on that very edge. The first successful review sets a used bit. The second attempt stays closed. A trusted persistent source must remember earlier use across resets.

## What we observed

| Stage | Trials reaching it |
|---|---:|
| Started | 32 |
| Complete raster returned | 25 |
| Challenge released | 18 |
| Assertion verified | 8 |
| One review | 4 |
| Second review or spend | 0 |

The four successes cover an ordinary press, release before pressing again, a changed decision and the largest unsigned 32-bit turn. Four verified assertions still met a stop, lost panel, repeated counter or expiry. A changed action, turn or refusal fails verification. [Recorded traces](evidence.json) store no signing keys or assertions.

The final ROM is 22,548 bytes, up 1,076 from On the Die. The card uses 512 × 7 bits and the font uses 1,024 × 5 bits. A 256-bit challenge register and control state are additional. One scan needs 24,576 pixel clocks. These are logical resource counts. Area, routing, energy and refresh rate have yet to be measured.

## Where the evidence ends

The 20-sample bounded SAT check abstracts frame events. It checks the controller's release ordering from reset and finds violations for six intentional changes. The end-to-end tests separately execute the processor and compare raster contents. Neither test proves correctness for arbitrary firmware or every history.

This is a digital model. The return samples stand for an honest panel receiver, with trusted local controls, clock, provisioning, anti-replay state and a dedicated path to the key. A receiver that echoes the correct bits while its glass shows something else passes the digital comparison. A shared computer could prompt a key for an unrelated operation. A physical device needs an isolated path, a way to identify which key prompt belongs to PECAN, and a test of the visible panel at the press. No physical key, screen or light was exercised here.
