# What would let the nametag speak for an AI?

[Experiment](Who-Asked.html) · [Rubric](rubric.md) · [Reference model](identity.py) · [Tests](verify.py)

## Follow one request

A human gives Cinder one blink on the amber lamp. Cinder and Juniper run on the same synthetic device D9 in alternative trials. The household OS can be replaced. The gate K4 keeps the owner’s decision, its device pin and its journal off the host.

~~~text
                 untrusted host OS
                 supplies two inputs
                         │
     ┌─ assumed protected boundary D9 ─────┐
     │ measured weights → inference → ask │
     │ device attester    session signer  │
     └───────────────────┬────────────────┘
                         │ signed request for K4’s exact ticket
                         ▼
     known keys → gate K4 checks the load, ticket and action
                         │
     human panel ───────►│ reserve ticket, seal G1, permit once
                         ▼
                       lamp ── light ──► independent observer
~~~

The ticket runs in the other direction before the request. The host may deliver messages but has no signing or grant button. In this single-process simulation the separation is expressed in the interfaces. Any real design needs an independent enforcement boundary. An OS allowed to control the signer could request the same signed words on its own.

## Four declarations

| Stamp | Issuer | Fields the application must check |
| --- | --- | --- |
| Measurement | D9 device key | Device key against an independent pin, boot challenge, model and emitter measurements, action policy, path type and session issuer. |
| Ticket | K4 gate key | Gate pin, measurement ID, fresh challenge and exact action including G1, lamp, operation and count. |
| Request | Key of this load | Issuer ID against the measurement, both prior stamp IDs, typed decision and exact action. |
| Report | K4 gate key | All three prior stamp IDs, gate context, decision, seal and light record. The simulator’s hidden start count never appears here. |

The checker verifies the presented proofs before interpreting the IDs. A Floor stamp ID identifies its unsigned body. It does not contain the signature. The report is an ordinary signed application declaration. It is not a Floor detached observation with a trusted time claim.

The [Book’s paired decision example](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/vectors/one-line-twice/README.md) motivated **Mixed tickets**. Two signed answers can share a rule and still refer to different choices. Here an authentic request for ticket A cannot answer a new ticket B, even if both name exactly the same action.

Every stamp deliberately has the same synthetic claimed time. The session changes on protected reload, and the gate’s own pending ticket and spend record decide currency. The random issuer nonce in a Floor envelope alone is insufficient. K4 supplies an independent challenge and retains its own current context. The [RATS architecture discusses verifier nonces](https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2) and [isolation of the attesting environment](https://www.rfc-editor.org/rfc/rfc9334.html#section-11). For a concrete example of public key, nonce and measurement fields in a hardware-backed design, see [Nitro Enclaves attestation documents](https://docs.aws.amazon.com/enclaves/latest/user/verify-root.html). This lab implements neither that platform nor a complete attestation service.

## Exactly which AI?

- **Device.** D9 maps to a pinned issuer. A self-selected key carrying the same display name fails that test.
- **Model build.** The measured files are [Cinder](cinder.json), [Juniper](juniper.json), [the inference and emission code](emitter.py) and [the action policy](amber.json). The example uses SHA-256 over their UTF-8 file bytes after CRLF-to-LF conversion, including the final newline. The verifier has separate expected digests. It checks the allowlisted emitter and policy and maps the recognized weights to a model name.
- **Load instance.** A fresh signing key is created for each load. The device vouches for that key together with the measurement and a boot challenge. Repeating the same weight file is a new instance. The key fingerprint in the picture is shortened for display. Decisions compare full IDs.
- **Request.** The protected path constructs its decision from the evaluated output. The synthetic host relay has a different path type. Even an honest signature on host-provided text cannot tell whether a model generated the text.
- **Permission.** The trusted panel permits a specific recognized model on this route. A ticket only identifies a question. The controller must still see a grant in force and an unused slot. A new instance can answer a new ticket under a still-valid model-scoped grant. A spent slot cannot be revived.
- **Effect.** A counted start and the subsequent observation are separate. The sensor may miss light. After retirement, missing evidence leaves the effect unknown. A replay after an observed G1 reports that earlier observation and zero new starts.

The fixture signs no assertion about who prompted inference. A valid load can be steered by its inputs. Changing only the external OS is modeled as a stutter on protected state. If the OS can change model pages, adapters, executable code, signer access or the verifier, the central premise fails. The Python simulation cannot enforce isolation against its own interpreter or process owner.

## The hardware seam

The [ticket bridge](ticket_bridge.sv) sits before the existing [grant logic](../the-witness/witness.sv). Its only request-side strobe is present. The other signals come from the assumed independent verifier, panel and supervisor. The signed records are checked in software. The RTL consumes trusted predicates for one fixed, latched request and does no signature arithmetic. The simulation does not implement the physical link between those layers.

The software assumes a serialized atomic ticket claim before dispatch. The RTL explores an implementation with a fresh erased byte for one ticket and a separate grant seal. Only a successful durable claim with readback can reach live dispatch. A partially written claim cannot recreate that state at reset. A completely erased survivor may be tried again because dispatch never occurred. A nonerased survivor blocks the ticket even if no blink happened. Losing power after claim can therefore leave a spent ticket alongside an erased lamp seal. The gate still consults both. Human withdrawal or lost qualification cancels a pending permit.

The active slot, model comparison and current-session pins must be maintained by trusted logic through the handshake. A grant cannot be switched underneath an in-flight request. This example has a single route and no slot recycling. Power cuts are ordered transitions with settled storage and ideal resets. It has no physical measurement of delays or asynchronous behavior. The digital test separately exercises stalls and cuts during programming. It does not prove equivalence between a hardware attestation engine and the reference checker.

## How little could live on the chip?

The four canonical Floor objects in **Original OS** occupy 1,411 + 1,181 + 1,224 + 1,788 = **5,604 bytes**. That excludes the separate rubric, reference files, labels and archive overhead. The three input stamps are shareable with an independent verifier. A 32-byte body digest can index a retained stamp and its proof. It cannot retrieve anything from an empty archive or prove that the proof was retained. A smaller locator needs an independent mapping.

For a physical prototype I would keep the root identity and isolated signing path in protected hardware, store the reference policy and freshness ledger at the independent gate, and keep full signed records in a separate local evidence store. The two application bytes for the ticket and seal are not the size of that whole system. This is a possible allocation, with no minimum-area claim. The shown D9 label and session fingerprint confer no authority.

## What can still go wrong?

If the measuring component lies about the output path, both the honest inference and the host relay could present the same declarations. Distinguishing them requires a trusted observation or isolation at the source. In a real household model that includes the loader, base weights, adapters, inference runtime, tools, output parser, protected memory and the last path to the signing operation. Policy updates, device replacement, protected counter recovery, revocation and rollback require explicit tests before any real effect.

The gate's report in the lab is reconstructed after restart from its assumed independent archive and surviving state. Public keys, evidence and example scenarios ship together for replay. Their co-location gives an outside reader no independent reason to trust that enrollment. No private material, household prompt, live consent or stable identity for an actual person or AI has been used.
