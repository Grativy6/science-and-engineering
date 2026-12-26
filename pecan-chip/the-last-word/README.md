# The Last Word · One reader at a time

[**Download the standalone handoff**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/the-last-word/The-Last-Word.html) and open the saved file in a browser. Keep the adjacent PECAN studies in your checkout for the Python and circuit tests.

[**Open the handoff**](The-Last-Word.html) · [Why it works](design.md) · [Chip description](dock_owner.sv) · [Map](MAP.md)

The household wants to replace its reader. A separate interlock beside the lamp wiring remembers which reader may act. Both readers may remember the same unused grant. Only the selected one can commit a spend and start the lamp.

## Try it

1. Choose **Planned handoff**. Freeze A. Copy Sam, River, Lee and Jo. Reboot at any point. Activate B only when all four records agree.
2. **Wake A**. Its original request belongs to generation zero and fails. Send a fresh request through B. River’s ready grant pays for one blink. Repeat the request.
3. Move the household back to A. The port name is familiar, but A is now generation two. Wake it with the original message and look at the reason for refusal.
4. Try **Reader A died**. The backup was taken before River spent amber. Restore only the independently approved directory. Pair chips and obtain fresh permissions before use. This viewer stops at the empty recovery state.
5. Try **a stale backup**. This deliberately bypasses the comparison with the frozen source. Only one reader is connected at a time, yet using old state allows two starts.

## What is carried

| Item | Verified planned move | Missing or uncertain source |
| --- | --- | --- |
| Four addresses, synthetic owners, model references and bookmarks | Copy and compare | Restore from a separately approved source if available |
| Public module enrollment | Check all twelve pinned choices | Reconfirm independently before new pairing |
| Current bindings, grant numbers, open and retired states for both lamps | Copy all four 16-bit words | Start empty |
| Old requests, outstanding tickets and volatile permits | Discard, require a fresh request | Discard |
| Reader private keys | Each reader uses its own identity | Never recover from a copied key |

The latter column assumes the old path can first be reliably isolated. A power failure or timeout alone does not transfer authority. If neither the interlock nor an independent way to disconnect the earlier reader survived, the procedure stops with both outputs held off wherever possible. No automated takeover is safe under the assumptions of this model.

The example directory is the entire synthetic directory in [Save My Seat](../save-my-seat/README.md). No private model, household transcript or physical secret moves in this simulation. The four seats begin with six ready and two retired lamp grants. The UI focuses on River’s amber grant. The observer’s start count is a test instrument and never participates in the controller.

## Replay

Open the HTML directly. Use Python 3.11+ and the [Book environment](../who-asked/README.md#replay) with adjacent studies for the full replay.

~~~sh
python -B dock.py
python -B transfer.py
python -B verify.py
python -B rtl.py
~~~

The last command also requires Icarus Verilog, vvp and Yosys. [Expected checks](MAP.md#checks)

## Unresolved

How should the household replace the output interlock itself? Its stored epoch, device enrollment and physical control of every output are the remaining trust boundary. We have not assumed a safe, automatic way to duplicate that authority.
