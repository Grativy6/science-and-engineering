# At Retirement

[**Step through OFFER**](At-Retirement.html) · [Same address twice](At-Retirement.html#loop) · [Instruction guide](instruction.md) · [Source kit](At-Retirement-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering to add a request instruction to [Ember Core](../../ember-core/README.md) after [Made This Turn](../made-this-turn/README.md) and publish the digital experiment.

**OFFER is 0x9000.** A successful retirement advances the program counter and sets a one-cycle bit in PECAN at the same edge. The integrated variant removes the external proposal input. Software cannot put a tag, grant, target or address in the instruction. The earlier 128-bit model readback, resident decision, slot checks, separate grant and final veto remain.

## Try these programs

- **Ask once.** Step back to Open. The core holds PC 00. Step forward to Capture. Retirement and the request happen on the same edge. Review comes two ticks later.
- **Stall** and **Cancel in flight**. A missed deadline or kill traps the instruction. The reservation cannot drift into tomorrow’s grant.
- **Loop** and **Second turn denied**. The same PC can execute twice. Both executions produce requests. Only a separate grant can authorize a second spend.
- **Last veto** and **Fault at spend**. A policy stop or a new processor fault prevents spending at the last edge.
- **Changed bus**. A store replaces the word on the instruction bus during Capture. Only the reserved instruction retires.
- **Fused sum**. A program branches on the result of two arithmetic operations. Compare the separate rounding case from the menu.

## Digital results

The [clocked study](records/README.md) compared all 65,536 first instructions against the original core. Only 0x9000 changed. The portable 26-program suite checks 234 execution edges. Source and mapped logic agreed. The portable kit contains only synthetic examples.

| SKY130 mapping | Cells | Flip-flops | Digital cell area |
|---|---:|---:|---:|
| Original CPU | 8,371 | 266 | 57,550.20 µm² |
| Complete extended CPU with PECAN slot gate | 8,483 | 278 | 58,343.46 µm² |
| Offer stage alone | 15 | 1 | 107.60 µm² |
| Updated PECAN slot gate alone | 86 | 11 | 723.19 µm² |

The combined difference includes the gate and changes to the processor. Separate mappings have different optimizer boundaries. Memories, trusted host, routing, physical timing and lamp hardware are outside these numbers. No silicon was fabricated.

Christopher D. Pang requested this release. [Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/at-retirement/At-Retirement.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/at-retirement/At-Retirement-Source.zip). Open the viewer locally. Neighboring studies require the collection.

In a checkout use `python3 -B replay.py --all` for the source checks and `python3 -B gates.py` for mapped gates. [Requirements](guide.md).

## Unresolved

The fixture assumes a trusted local program path. The retirement event is a fresh execution. Repeating an old idea in a new execution remains possible. The tag identifies the original four-entry resident table. Its identity does not extend automatically to the instruction memory or a neural checkpoint. The study exercises a small row of Ember’s arithmetic and a deliberately added branch. It does not run the full writer as a decision maker. Actual spending, durable records and physical effect remain separate.
