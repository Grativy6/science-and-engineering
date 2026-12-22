# From a rotating drum to one connected sheet

[Graphene Forge](../README.md) · [Open questions](#open-questions) · [Calculation map](MAP.md)

Follow one spot on a copper drum. Carbon lands there, the spot rotates away, and the surface has time to cool. On the next pass, **does new carbon extend the edge of a sheet or pile up on top?**

The long-term goal is graphene that can travel on a support and wind onto a roll. The first proposed milestone is smaller. Identify one connected graphene patch across a declared area, transfer it to a support and find that same patch intact.

**Project status.** Christopher D. Pang proposed the rotating collector. The repository contains timing calculations and interactive models. The proposed reactor has no experimental results reported here. The drawings explain the concept and leave dimensions, operating conditions and hardware qualification open.

## Follow the copper

![End view of a fixed central source and moving copper collector, with a wall section showing the deposit, copper, backing and cooling region.](collector-section.svg)

In this version, a central column carries stationary electrodes. An electric arc would release carbon from graphite. A drive at the neck turns a surrounding collector while the column and enclosure stay fixed. The inner copper face receives material. The backing provides a possible path for heat to leave the face.

At the neck, the design separates two mechanical jobs. A fixed collar supports the column and routes services into the chamber. A sleeve around that column turns a support cage connected to the collector. The question for a mechanical mock-up is whether the gap stays uniform around a full turn while the service connections remain still.

Three boundaries can occur in three different places.

- **A physical joint** separates parts of a segmented collector. A continuous drum and a carrier with removable plates are both candidates.
- **The edge of the product** determines what can be lifted as one piece. A small removable tab of material may be easier to inspect first. A joint in the support could also interrupt growth.
- **A measurement boundary** divides the surface into regions for averaging. Forge starts with twelve equal regions. Drawing twelve marks on a continuous drum leaves its heat flow unchanged.

The current model assigns one independent heat history to each region. Whether a region corresponds to a real part depends on how far heat spreads during the interval between arrivals, including across any joint.

## Does the wall see a pulse?

The key input to Forge is **carbon arriving at the wall**. A pulse in the source current gives a timing reference. Travel across the gap can delay or spread the arrival. The angle over which it lands matters just as much.

Imagine a uniform ring of arriving material. Turning the collector leaves every spot under the same flux. Now imagine a narrow band arriving from one direction. Each spot passes into and out of that band, even with a steady source. Pulsing that band introduces a third possibility. The same spot might be hit repeatedly while another is missed.

**Try it in the [offline lab](../reactor-lab/index.html).** After [downloading the repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip), extract it and open `graphene-reactor/reactor-lab/index.html` with its companion files in place.

| Keep 12 pulses | Change one setting | What to look for |
| --- | --- | --- |
| Reactor, 30° footprint | Switch the advance from 120° to 150° | The number of patches reached changes from 3 to 12. |
| Reactor, 360° footprint | Try the same two advances | Every patch gets 1/12 of each pulse in either run. |
| Optimize → Patch J, 150° footprint | Compare 30° and 150° at a three-interval half-life | J receives five hits either way. Spacing them out lowers the peak heat index by [29.22%](../analysis/PROOF.md). |

The pulse count, plume width and advance are independent controls in this model. The advance is the change in plume position **in the drum’s coordinates** between arrivals. The model cannot distinguish two speeds that differ by one full revolution per interval. A finite pulse duration could distinguish them.

## Where a hot spot hides

The [Patch G experiment](../patch-g/Rotation-Proof.md) holds exposure fixed and changes how finely we read the surface. Use a 300° plume, center the first pulse on A and let the heat index halve every three pulse intervals. G spans 30° on the opposite side. Split it down the middle.

Read each row from left to right. Start at zero. At each pulse, multiply the previous reading by $2^{-1/3}$, then add 0.10 for a full hit, 0.05 for a half hit or zero for a miss. The two halves use the same units per area so that their mean gives the whole patch reading.

![At a 60 degree step both halves of G miss pulses 1 and 7. At 150 degrees one half misses 1 and 8, the other 1 and 6. The mean conceals the hotter half.](patch-g-readings.svg)

At a 60° step, both halves get a break on pulse 7. At 150°, one half gets its last break on pulse 6, then takes **six full hits in a row**. The other half gets a break on pulse 8. Averaging the two gives 0.414219, slightly below the 60° value of 0.415064. The hotter half reaches 0.421562, above it. All values are relative heat indices per 30° of surface.

There is a second way to change the ranking. Keep twelve regions and move the first pulse toward B. At the same cooling rate the +150° and 60° runs [trade places near 12.27339°](../half-a-patch/the-middle.md). This crossing applies to the twelve-region reading. The finer reading favors 60° across that range of starting positions.

A useful physical comparison would measure the same surface at fine resolution, then average those readings over wider regions. That separates a change in the readout from a change in the drum. A second comparison could put an actual joint between the regions and test whether it changes the temperature history.

## What crossed the gap?

There are at least three ways a patch could begin. Flakes could form in flight and land on the copper. Smaller carbon species could arrive and assemble on the surface. An arriving fragment could seed growth that continues on later passes. These routes could coexist.

![Two carbon islands on copper. In one proposed outcome later carbon closes the gap. In the other it adds thickness and the gap stays open.](next-pass.svg)

The two sketches add the same amount of carbon. A mass reading alone cannot tell them apart. Even if the edges meet, the seam and the layer count still need examination. Lowering a heat peak is a question the optimizer can answer. Whether a cooler surface helps the edges join remains open.

### What other experiments establish

- **Carbon in flight.** In a different arc system, Qin and colleagues observed nanospheres or nanohorns in helium runs and few-layer sheets under other gas conditions. That makes the arriving material worth characterizing independently. [Qin et al., Carbon (2016), Fig. 1](https://doi.org/10.1016/j.carbon.2016.02.074)
- **Coverage on copper.** Lux and colleagues reported incomplete coverage, a closed monolayer and evidence of extra layers as exposure increased in a magnetically filtered arc system with heated copper foil. Their apparatus differs from the proposed drum. [Lux et al., Materials (2018), §3.1](https://www.mdpi.com/1996-1944/11/5/804)
- **Handling a sheet.** Bae and colleagues demonstrated roll-to-roll processing of large films grown on flexible copper by chemical vapor deposition. That work gives a reference for supported transfer. The growth process here remains a separate question. [Bae et al., Nature Nanotechnology (2010)](https://www.nature.com/articles/nnano.2010.132)

## Open questions

The most useful first observation is a map of **arrival versus angle and time**. It would tell us whether the timing experiments apply to this collector at all.

| Question | Evidence that would help | What it would change |
| --- | --- | --- |
| Can the moving shell keep a consistent gap? | In a non-powered mock-up, map the separation between the fixed core and the collector at multiple angles and positions along the axis. Compare a continuous shell with a segmented carrier. | A repeating change in separation could make the deposit vary with angle even under a steady source. |
| Do distinct arrivals survive the trip? | Compare a time-resolved arrival signal at several wall positions with source timing and drum angle. Record the response time of the detector. | If arrivals overlap into a steady signal, model continuous exposure. If they remain distinct, use the measured footprint and delay. |
| Does a plate share heat with its neighbors? | On a non-arc thermal test article, compare face-temperature histories within a plate, across a joint and on the backing. Repeat on a continuous surface. | A response across a joint would call for heat exchange between regions. A slow response through the backing would weaken its use as a proxy for the face. |
| Is rotation changing where carbon lands or what it becomes? | Compare stationary and moving collectors. Map local dose, temperature, coverage and layer count at corresponding positions. Compare regions with matched local dose. | More even mass alone supports redistribution. A repeatable change in structure at equal dose would justify studying timing and temperature together. |
| Where do the first sheets form? | Compare material sampled in transit with early deposits on copper and an unexposed reference. Record how collection could have changed the sample. | Sheets captured upstream would support an in-flight route. An empty sample alone cannot rule it out. |
| Does a patch survive transfer? | Mark the area in advance. Register microscopy and Raman maps before and after transfer, with the same landmarks and a stated spatial resolution. Report holes, new cracks, layer variation and the largest connected area. | A patch continuous on copper but broken on the support points to a transfer problem. A gap already visible on copper points back to growth or coverage. |

### A useful result to share

Include the collector geometry, whether each boundary is a seam or an averaging line, the area and resolution of every reading, how the source and wall signals were synchronized, and the uncertainty. Distinguish a **calculation**, a **test on a surrogate** and a **material measurement**. A result showing that pulses disappear before reaching the wall would be especially valuable. It would tell us which part of the model to replace first.
