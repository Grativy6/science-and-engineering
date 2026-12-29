# Signed at the Lamp

[Try the bench](Signed-at-the-Lamp.html) · [The earlier receipt](gleam.md) · [Reproduction and controls](reports.md#signed-at-the-lamp) · [Resident bench](Bench.html).

Can PECAN establish which module signed a receipt? We gave each simulated module a hardwired name, a dedicated signing key and a local pickup. PECAN keeps a separately enrolled public key for each name.

**The signature identifies the enrolled key that signed the report.** Calling that the physical lamp relies on correct enrollment and exclusive key custody inside a module whose signing port accepts only its own fresh observations. Neither the sensor nor a physical key store was built in this experiment.

## Give them identical evidence

Open **Same flash** and select **Verify in this browser**. Both modules report 01001. The browser checks the actual signed bytes under both pinned keys. It identifies one report from A and one from B. This is an isolated calibration with identical inputs. Two reports of light do not meet the rule for a single intended blink.

Choose **One step**. The requested lamp reports 01001 and the other reports 00000. **Swap cables** delivers those signatures in reverse order. The slots still fill according to the verified keys. The simulation changes delivery order only. Physical socket location is outside the proof.

Choose **Old pair**. The modules really signed both reports. PECAN recognizes the senders and refuses both reports for this turn. In **Replacement** a spare has the same name and can sign the same data with its own key. Checking that key succeeds. Neither enrolled key accepts it.

## Three separate decisions

1. **Who signed?** For each fixed-length message, the [verifier](lampname_keys.py) checks both enrolled public keys and identifies the sole match. A label in the message cannot select or replace the enrollment. A valid signature under a spare’s own key gives that spare no enrolled slot.
2. **Is this the pending turn?** PECAN reserves a new 128-bit challenge and the selected lamp at the vote. The two modules latch that context before release. The reader requires a real release request, the right reader and purpose, the saved challenge and target, and a matching hardware name. A slot accepts one report. Reset or cancellation closes the opportunity. The challenge source must avoid reuse across restarts.
3. **What happened?** I chose a conservative two-report rule. The intended lamp must report its driver and a complete optical flash. The partner must report quiet. One current signature can establish one sender while the overall observation stays incomplete. A receipt never gives permission to start a lamp.

This follows the verifier-challenge approach in [RFC 9334 §10.2](https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2). A fresh signature alone does not date an old measurement. The capture circuit reserves the turn before the light and accepts only a single observation window per reset.

## What was built

~~~text
     local A driver + pickup                  local B driver + pickup
              │                                        │
      fixed A port + turn                     fixed B port + turn
              │                                        │
     key A signs statement                   key B signs statement
              └──────────── unordered delivery ─────────┘
                                   │
                        check both enrolled keys
                                   ▼
                 signed name + current turn + empty slot
                         │                    │
                      A record             B record
                         └──── check requested blink
~~~

The [SystemVerilog ports](lampname.sv) use the same single-lamp bit layout in both modules. Only their local driver and local pickup are connected. At tick 28 the vote reserves the context. The earlier reader can request release at 47. The local evidence is sealed by 50. Each sender holds its own immutable statement. A receiver takes a verified statement and its signer indication as one atomic input. The sender and receiver passes use real hardware simulation, with actual signatures checked in Python between passes. This is a separate observation path. It never changes the earlier return cable, grant or actuation.

The [Python signing fixture](lampname_keys.py) uses the established [Ed25519 signing and verification library](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/). Each lamp has a distinct signing object fixed to one port. Only the public records are saved. The operating system, Python process and handoff between the simulation and verifier are trusted for the run. Neither a hidden physical key nor a synthesized signature engine is claimed. The browser independently verifies saved messages with [Web Crypto](https://www.w3.org/TR/webcrypto-2/#ed25519). The page and public keys provided with it need their own trusted distribution.

## Bytes on this bench

| Bytes | Content |
|---|---|
| 0–15 | ASCII PECAN:blink:v01 followed by one zero byte |
| 16–23 | Eight-byte reader identity READER01 |
| 24–39 | Reader’s fresh challenge, in big-endian order |
| 40 | Requested lamp, 1 or 2 |
| 41 | Sender code shifted left by five, plus the five-bit local report |
| 42–105 | Ed25519 signature over exactly bytes 0–41 |

Each transmitted example uses 42 message bytes and 64 signature bytes. A complete pair is 212 bytes before any framing or the outbound challenge. The pinned public keys take 64 bytes together. The [signature format](https://www.rfc-editor.org/rfc/rfc8032.html#section-5.1.6) is standard. This bench uses its own fixed message layout.

## Cost of the digital part

| Mapped block | Flip-flops | Cells | Library area |
|---|---:|---:|---:|
| Lamp A observation port | 144 | 375 | 1125.712 |
| Lamp B observation port | 144 | 375 | 1125.712 |
| PECAN receipt checker | 145 | 830 | 1650.530 |

The fixed name bits became constants in both mapped ports. The three blocks together used 433 flip-flops. Three 128-bit challenge copies account for 384. The other 49 cover local edge marks, turn state, the selected lamp and returned evidence. These are separately mapped blocks, excluding the previous reader, key stores, randomness, signing and verification engines, physical sensors, wire protocol and timing. Their areas are library estimates. The simulation makes no claim about how fast an actual signing device can respond.

## Unresolved

**False pickup** still produces an authenticated mistaken report. A signature cannot tell whether the light came from the intended emitter or whether anyone saw it. A copied signing key would identify the same key holder in this model. Protecting the physical key, calibrating pickup placement and replacing a module without losing its enrollment history are separate engineering questions. No key rotation or durable per-device registry was installed.
