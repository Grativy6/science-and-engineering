# PECAN · Who Asked?

[**Download the standalone page**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/who-asked/Who-Asked.html) and open the saved file in a browser. The experiments use synthetic keys and two tiny fixed models. The Python replay needs the adjacent Witness directory and the Book of PEACHES dependency described below.

[**Open the offline lab**](Who-Asked.html) · [Trace one request](design.md) · [Signed request](evidence/ask.floor.json) · [Map](MAP.md) · [The Witness](../the-witness/README.md)

**Is it enough to read “D9 asked for a blink” after the computer has replaced its own operating system?** D9 is a name anyone could repeat. In this bench the gate also checks which measured model load controlled the request port when the exact action was issued.

## Try these pairs

1. **Original OS → Rewrite OS.** Watch the session fingerprint. These are two branches starting with the same outstanding request and unused grant. Replacing only the external host changes neither the protected load nor the request. Now choose **Ask twice**. This branch follows the first acceptance. No second start.
2. **Swap model → Reload Cinder.** Juniper and Cinder both ask for one amber blink on D9. K4 knows both, but the physical panel grant names Cinder. Reloading Cinder gives the same model a different session key. Select **Old session** to see what happens to its earlier request.
3. **Host relay → Another D9.** A genuine device may faithfully sign text supplied by its host. A different device may display the same name. Both can present valid stamps. Neither example establishes Cinder as the requester.
4. **Mixed tickets → Fresh request.** Compare the ticket ID in the request with the current ticket. K4 agrees only when the stamp IDs match.
5. **Cut before light → Cut after light.** Different lamp histories have the same surviving report declaration. A correct account of the request leaves the physical outcome open.

Under **Open the Book**, inspect the exact declaration in each stamp or download its Floor JSON. The offline HTML runs alone. The linked notes and scripts are companions.

## What actually runs

Two small, hand-set integer neural networks run locally. They have two inputs, two ReLU units and one threshold output. With input (1,0) both request a blink. With (0,1) only Juniper does. Input (0,0) produces no request. No household data, production AI, physical lamp or live OS replacement is involved.

The [Book of PEACHES Floor v1](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/FLOOR.md) supplies the wire format, canonical encoding, signing message and independent verifier. Standard Ed25519 signatures are real. Keys were freshly generated for the exercise and private keys stayed in process memory. [The rubric](rubric.md) gives the four declarations their additional application meaning. Its ID is carried in each stamp. Standard Floor verification can succeed even when the gate refuses.

The assignment of D9 to an enrolled public key, protected execution and the human panel are simulated trust assumptions. The Book does not certify them. The strongest claim here is conditional attribution to one measured execution path. It does not establish a person’s intent, who selected the inputs, a persistent personality or an operating system’s honesty.

## Replay

Use Python 3.11+ and a trusted checkout of the [Book](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/pyproject.toml) with its dependencies. For a source checkout, set PEACHES_BOOK_ROOT to the repository root. With the package installed the variable is optional. The original run used cryptography 50.0.1. From this folder run the following.

~~~sh
python -B fixtures.py --check evidence
python -B verify.py
python -B rtl.py
~~~

The first command checks the recorded branches. The second crosses all measurement, ticket and request records and exercises the panel and journal. The third needs Icarus Verilog and vvp. Keep the adjacent [Witness](../the-witness/) files in place. To inspect a single exported stamp with an installed Book checker, use `peaches-check stamp evidence/ask.floor.json`.

A fresh `python -B fixtures.py --create NEW_FOLDER` generates independent synthetic identities and alternative trials into a new directory only. Their keys and IDs will differ from the saved exhibit. The fixed deck can be replayed fully offline.

## Unresolved

[Still Cinder?](../still-cinder/README.md) follows the original model through two possible lessons and tests what happens to a grant when the weights change.

A real chip needs custody of its device key and its verifier references, a measured and protected execution path through the last output byte, durable one-use state and an independent physical grant. What should survive an approved model update, and who can decide whether the new model inherits any pending work?
