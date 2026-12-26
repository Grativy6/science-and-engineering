# Through the Detector · Model map

## Human notes

Chris asked for a public experiment and its mathematics that another reader could run, question and extend. The starting question came from [The Second Pass](../second-pass/README.md#a-question-to-take-further).

## Routes

- [Guide](README.md) · [Original challenge](README.md#the-original-challenge) · [Offline lab](Through-the-Detector.html) · [Sample geometry](two-samples.svg)
- [Proof](two-readings.md) · [Independent numerical and rational checks](check_detector.py) · [Replay in Node](play.cjs) · [Optional heat reconstruction](check_heat.py)
- [Three Contacts](../three-contacts/README.md) · [Optimality proof](../three-contacts/three-contacts.md) · [Rational check](../three-contacts/check_three_contacts.py)
- [One Clock](../one-clock/README.md) · [Optimal period and rounding window](../one-clock/one-clock.md) · [Try two periods](../one-clock/try_clock.py)

The HTML holds the equations in `detector-models`, the fixed synthetic examples in `case-data` and the controls in the last script. Open it locally with the fragment `#late`, `#pair`, `#blind`, `#heat` or `#swap`. The default view compares the two shapes using one reading. Each view exports a JSON snapshot.

## What the checks establish

**Instrument.** The first-order model uses one fixed unknown delay per pulse. Each candidate shape can choose a different delay. The [proof](two-readings.md) covers all single times and the stated pair at τ = 0.2. The Python script bounds exponentials with rational intervals and verifies the strict inequalities. For other times it splits the continuous delay range at each rate change. Each piece traces a line segment in the two-reading plane. Half the smallest maximum-coordinate distance between the two sets is the critical error. The arbitrary-time search uses floating point.

**Blind trials.** Allow any mass fraction x from 0.20 to 0.30 in each outside slice. The browser solves for the interval of compatible x values. Each decision requires the entire interval to favor the same rotation. The extra sample at 0.31 has zero injected error in these examples and is evaluated with the same ±0.02 allowance. The Python check probes membership in the two reference intervals from the opposite direction, holding x fixed and solving for delay. The Node check tests 11 response times, six delays, 51 shapes and nine error pairs. Of 30,294 cases, 18,452 gave the correct thermal decision and 11,842 remained unresolved. These counts describe this grid only.

**Wall.** Twelve pulses cross a uniform, continuous periodic wall. The plume covers 300°, the collector advances 60° or 150° per interval, and heat decays with a half-life of three intervals. Dose is equal. A positive peak difference (150° minus 60°) favors 60°. At zero sharing, use moving edges and evaluate the peak at rate and illumination boundaries. Python checks the tie near x = 0.263047674332 with integer angle ticks and 65-digit decimal arithmetic. The detector response time and the wall cooling time are separate parameters.

**Heat sharing.** The parameter σ is the angular standard deviation of diffusion in one interval. For nonzero spread the table uses Fourier modes in a rotating frame. At equal pulse phase the continuous solution adds a nonnegative older history to a translated copy of the previous history. Cooling and diffusion cannot raise the maximum in a dark gap. The fine runs therefore sample the final illuminated interval. Truncating the Fourier series can violate positivity. The optional check compares separate full and final runs at zero spread on the coarse grid. Their peaks differ by up to 2.98 × 10⁻⁶.

The two fine grids use 11,520 and 23,040 angular points with 48 and 96 samples per rate slice. A sign is shown only if both estimates have that sign and their change is smaller than either magnitude. **Hold** marks a failed comparison. This rule is a numerical diagnostic. It gives no rigorous error bound. The separate cell method uses 720 and 1,440 cells at σ = 0°, 2°, 5° and 10°. At zero the integral point solution takes priority over both discretizations. The 720-cell flat result has the wrong sign.

**Kernel swap.** This example allows a wider class of detector responses. The integer convolution check gives the same record in either order. A separate calibration reveals the difference.

## Release

25 December 2026 · Hearthline Engineering prepared this extension at Christopher D. Pang’s request, following Chat Hearthline’s rotation studies. The checks above accompany the public release. All observations here are simulated.

## Unresolved

[What if the actual period is hidden?](../one-clock/README.md#the-hidden-clock-challenge) What survives clock drift, a bounded response time, asymmetric arrivals or a sensor that has yet to settle from the previous pulse? Which detector response and surface model fit independent measurements?
