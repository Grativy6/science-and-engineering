# Same Socket

[Try the handoff](Same-Socket.html) · [Previous identity experiment](lampname.md) · [Tests and replay](reports.md#same-socket) · [Resident bench](Bench.html).

Can a replacement continue a household’s work without taking credit for an earlier blink? **The socket keeps the history. Each report keeps its original signer.** PECAN saves the enrollment when the turn opens. A later appointment changes which key can answer a new request.

## The same 42 bytes

Start with **Whose blink?** and press **Verify both signatures**. The preceding lab already contained the best possible test. Its enrolled module and its unenrolled spare had both signed the exact same one-step statement. Each signature is genuine under its own key.

| Which public key is used? | Original signature | Spare signature |
|---|---|---|
| Key when the request opened | Verifies | Rejected |
| Replacement’s key alone | Rejected | Verifies |

The second row is the faulty shortcut when judging yesterday’s blink. Selecting a key from the current socket directory would reverse the attribution. The archived enrollment and the exact signed report both stay with the turn. Changing a lamp, relabeling it, or presenting a different valid signature cannot update that historical entry in this model.

The original [public example](https://github.com/Grativy6/science-and-engineering/blob/bb90fc23d5b2c4272c802d685ed8af078a334a99/pecan-chip/resident-interlock/lampname.md) contains 1,790 source cases. The viewer preserves all 966 signed pairs, totaling 1,932 reports, and all 824 cases without a signed pair. It also preserves the two same-message spare controls. These are independent test histories. We did not infer a wall-clock order for them. The original private signing material was never saved. The old public keys suffice to check the signatures.

## A live replacement with the other lamp still working

The second tab runs a separately commissioned household using fresh keys and the actual simulated lamp observation ports. The old archive is bound into its opening checkpoint. The independent enrollment lets B keep one private key throughout without recreating any old secret.

1. The local reader opens each turn with a fresh challenge and records the target and current enrollment. A and B supply independent signed reports. The first three turns include two clean blinks and a dark emitter.
2. On turn four B reports quiet. A fails before its report reaches the household. The owner authorizes an appointment that names the old key, new key, slot, new enrollment number, prior journal entry and unfinished turn. No signature from the broken lamp is required.
3. The same transition closes that incomplete turn. B’s report is retained. A spare that signs the missing message can verify under the new key but cannot fill the old A slot. If the last response and replacement coincide, replacement wins.
4. Turn five uses a new vote and a new challenge. The new A can report a blink of its own. B’s key stays unchanged. The following turns exercise B, A, a misdirected light and a local stop.

The [signed history](socketlab_history.py) uses one simulated household owner for initial pairing and replacement, and a separate reader for openings and accepted reports. A signed statement includes a sequence number and the digest of the preceding signed event. The household keeps a trusted checkpoint containing its public keys, the old archive digest, the final entry digest and count. Verification checks the full sequence. No receipt is rewritten or signed again on behalf of a retired key.

The distinction between a signing key’s active lifetime and a longer period for checking earlier signatures also appears in [NIST SP 800-57 Part 1, Rev. 5, section 5.3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-57pt1r5.pdf#page=49). The [previous challenge rule](https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2) still applies. The reader’s record of the turn supplies the association with a particular enrollment.

## From a turn to a transistor

See Branch Education’s [How do Transistors Build into a CPU?](https://www.youtube.com/watch?v=_Pqfjer8-O4). **Inside the gate** follows one small part of this decision through the levels illustrated in the [NAND discussion](https://www.youtube.com/watch?v=_Pqfjer8-O4&t=1046s). The logic and drawings here are original. No video media is embedded.

The [selector](socketlab.sv) has three inputs. One bit chooses the original or replacement enrollment. Two signals describe which key matched the verified statement. In logic notation the answer is

~~~text
match = (old_ok AND NOT newer) OR (new_ok AND newer)
~~~

One copy applies the saved enrollment to an old record. Another applies the current enrollment to an incoming reply. The two outputs have different jobs. A successful historical lookup cannot supply a live approval.

The four NAND gates are also [modeled with sixteen ideal switches](socketlab_cmos.sv). Each gate uses two upper paths in parallel and two lower switches in series. The synthesis tool implements the isolated selection function as one MUX2_X1 standard cell. The three descriptions agree on all eight input combinations. The sixteen switches are a teaching implementation. They do not give a transistor count for the mapped library cell.

| Block in this mapping | Flip-flops | Mapped cells | Library area |
|---|---:|---:|---:|
| Original receipt checker | 145 | 830 | 1649.998 |
| Checker with handoff | 146 | 856 | 1666.756 |
| Difference | 1 | 26 | 16.758 |

These are digital costs for one change of A with B unchanged. The extra bit distinguishes two enrollments. The log and the mapping from keys to device identities live outside this circuit. Signature checking, protected key storage, owner authentication, a physical write transaction and rollback-resistant storage are excluded. No physical device was operated.

## Unresolved

The reader trusts the current enrollment restored while offline and the history checkpoint. A replacement cannot appoint itself. If the trusted checkpoint and the entire history can both be replaced together, this demonstration cannot detect that rollback. The offline page carries its own example trust anchors. A deployed reader would need independent protection for them.

A key that was stolen or shared raises a different question from an ordinary breakage. So does a sensor that reports the wrong light. The record preserves exactly who signed which evidence and when it belonged to a turn under the model. It cannot prove physical light, a human observation, or an exact real-world time. Another replacement would require another distinct enrollment or a safe policy for recycling indices.
