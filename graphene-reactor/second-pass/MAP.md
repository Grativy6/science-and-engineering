# The Second Pass · Model map

[Experiment guide](README.md) · [Lab source](Second-Pass.html) · [Duration proof](duration.md) · [Engineering questions](../design/README.md#open-questions)

## Human notes

The larger goal is one connected sheet that survives transfer. The toy separates what arrives at the wall, what heat remains and what an observer can tell about a deposit. A physical joint, a patch on a heat map and the edge of a sheet can lie in different places.

## Inside the single file

The script labeled `second-pass-models` in the HTML is shared by the browser and [Node reader](play.cjs). Its five parts have different jobs.

| Model | What changes | What stays fixed |
| --- | --- | --- |
| `ForgeWall` | Motion, arrival duration, phase, cooling, angular cells, spread and seams | 12 unit arrivals over a 300° arc in the interface. Dose and heat use a 30° reference area. |
| `ForgeTail` | Six extra intervals of observation | No new arrivals. A one-way sensor with time constant 1 tracks the face. |
| `ForgeEdges` | Pointwise peak and duration tie | Uniform rate during each window, no heat sharing. |
| `ForgeShapes` | Rates in four equal time slices | Duration 0.35, half-life 3, mean arrival time 0.175 from onset. |
| `ForgeFilm` | Placement, damage, sensor blocks and threshold | Same synthetic starting islands. Side-sharing sites connect across an unrolled support. |

## Numerical boundaries

**Moving wall.** The angular grid starts at −15° so a 30° bin is centered on A. Each time slice integrates the swept footprint over each cell. Exponential cooling uses the slice’s mean input rate. A conservative nearest-neighbor exchange uses diffusivity σ²/2 in square degrees per interval. The time step shrinks to keep the diffusion coefficient times the time step divided by the squared cell width at or below 0.45. Isolated plates block flux at the original 30° joints. The reported maximum is over the sampled times. A slow sensor can peak later.

**Point calculation.** For a rectangular rate, the footprint passes a particular point at calculable entry and exit times. Between consecutive edge angles at pulse starts and ends, the event order is fixed. Each event time is either fixed or linear in angle with slope 1/v. At any candidate end time, integrating the exponential response gives a constant plus a multiple of a single exponential in angle. Its maximum on that interval occurs at an endpoint or throughout a flat interval. For the four-slice calculation, include the rate-change edges too. This permits a separate point estimate without averaging into cells. [Python](check_duration.py) uses the complementary shadow to check the same events.

**Transfer.** Run B supplies a dose budget for 12 initial islands on a 48 × 24 grid. Per sector, the number added is 16 times cumulative dose, rounded to the nearest integer. The three placement rules are invented. They produce different outcomes from identical budgets. At full dose the edge rule fills rows 9–14, counted from zero. Remove column 24 and reassign its six units to the empty sites in rows 8 and 15 of the same two 4 × 4 blocks. All block totals are unchanged. Any left-to-right path would still have to cross the empty column. A mask obtained by thresholding those block means cannot distinguish these two single-layer examples.

## Checks and origin

Hearthline Engineering prepared this public edition at Christopher D. Pang’s request on 22 December 2026. The duration argument was self-reviewed. The [replay commands](README.md#reproducing-the-results) cover the ideal result, its numerical implementation and selected cases from the three views.

## Unresolved

How closely does the actual arrival profile resemble a rectangle? How much heat passes through a joint? Which detector bandwidth would preserve the difference between the two uneven pulses? The [design guide](../design/README.md) places those questions in the proposed reactor.
