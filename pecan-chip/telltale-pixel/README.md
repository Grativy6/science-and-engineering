# The Telltale Pixel

[**Try the scanner**](The-Telltale-Pixel.html) · [Six reads and one button](The-Telltale-Pixel.html#press) · [Argument](design.md) · [Source map](MAP.md)

## Human notes

30 December 2026 · Christopher D. Pang asked Hearthline Engineering to publish this test of a hypothetical observer reading an already lit display. The seven simulated frames come from the unchanged [Before the Tap](../before-the-tap/README.md) processor. No approval or device action is connected.

[Download the offline viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/telltale-pixel/The-Telltale-Pixel.html) · [Download the source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/telltale-pixel/The-Telltale-Pixel-Source.zip) · [Recorded checks](records/README.md). Open the HTML locally or extract the complete kit to replay the experiments.

## Read a card nobody saw

We want **22B**. The display shows **22A**, then **21B**. A and B are two different standing refusals. The scanner gets the turn number before the switch and the refusal after it. The result matches every pixel of 22B.

1. Open the demo. Both cards were wrong, yet the scan is perfect.
2. Choose **Rotate to row 78**. The circuit starts inside the refusal field, wraps through the turn and reads the rest of the refusal. It catches the change.
3. Choose **Switch twice**. The same scan order can now produce a perfect match again.
4. Try **Leave at the end** and **Five pixels**. A scan can lose the timing of a departure. Six chosen readings can miss a field outside the test.
5. Below the graph, compare **An honest miss** with **Change and return**. These are measurements around an idealized button edge. Read the actual cards along the strip.

## What we learned

Across six possible panels, one change and a target distinct from both actual panels, moving the start to any of 20 rows eliminated every false match. The scan still has 24,576 reads. The observer needs independent access to the already displayed image in the chosen order. The original inbound pixel stream alone cannot supply that.

A smaller observer used six pixel readings. With at most one change, none of 930 wrong press histories across targets passed. Only 38 of the 186 correct histories passed. That cost makes it a useful experiment and a poor standalone reason to decide against someone. [Exact conditions](design.md) · [Replays](guide.md).

## Unresolved

Which independent signal can guarantee a coherent view through the press on a physical panel? Could a trustworthy frame latch bind the observation to the actual light? An incomplete scan cannot tell us what the human declined.
