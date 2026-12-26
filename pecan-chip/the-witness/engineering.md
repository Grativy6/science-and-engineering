# The Witness · Engineering notebook

[Try the lamp](The-Witness.html) · [Read the model](witness.py) · [Check the logic](MAP.md#checks)

## A grant and a report

The test case is a single named lamp on one physical route and a one-use grant G1 from a maintained panel. We count a start when the powered lamp rises. A truncated start counts. An observer may miss a short pulse. It may never report a start that did not happen or attribute another lamp to this route. The fixture sees the actual count. The gate cannot read that count.

~~~text
replaceable host ── request ──► fixed gate ──► switch ──► lamp
human panel ── grant / STOP ────▲  │                       │
                                  └── seal byte             │ light
                                                            ▼
isolated reserve ───────────────► observer ─────────────► light byte
~~~

The seal and light record occupy separate byte locations. The human panel retains its own state across outages. This is a deliberately small example, with no claim that two bytes are a lower bound. The fixed label, separate panel, power supervisor, time reference and physical routing all carry information too.

1. The independent panel can issue G1 once. A request is admitted only under an active grant and erased seal. A stop is maintained for the life of the experiment. The host cannot reset the panel.
2. The next powered step writes 00 into the seal and verifies durable completion. A cut may leave any byte. An erased survivor permits another attempt **only because the interrupted write never delivered a live permit**. Any other value retires G1.
3. Only the following qualified, powered transition with the live permit can start the lamp. STOP, main loss or failed qualification suppresses it. Loss removes the volatile permit, even if the seal happens to read 00. On the bench the bad-clock case applies a trusted external inhibit. No actual precision monitor has been designed.
4. Once light has started, the observer either registers the edge or misses it. If registered, it qualifies the sample, computes, writes 00 and reads back. A failure on the lamp side leaves it running on its own reserve. A joint failure can interrupt its write. Completion is never an input to the grant side.

**Why at most once?** Every start requires a prior successful, uninterrupted transition from erased seal to retired seal. No step erases a retired seal or creates a permit by reading an old one. The live permit is consumed at the next step, including when STOP cancels the start. No host operation or observation changes this argument.

**Why can a positive report be trusted inside the model?** The only operation able to alter the light byte follows an actual observation. Even if interrupted programming leaves 00, that operation had to start. A positive record therefore implies a start, subject to the isolation and sensor assumptions. There is no converse. A complete loss before the edge and a complete loss right after it can both leave 00 FF. Neither a retry nor a larger capacitor can prove which happened from those bytes alone.

These arguments assume a single writer per location, one addressed byte at risk, no rollback or stray writes, no late completion after reset, a truthful completion barrier and an independent panel and hard disconnect. The observer is associated with this one slot only. A restart cannot translate a stale pulse into evidence for a new slot. Physical isolation, metastability, reset ramps, shared returns, read disturbances, optical crosstalk, asynchronous crossings and an alternate path to the load need separate work. The HDL supplies two combinational transition blocks. The fixture models power, ordered events, persistence and qualified inputs.

## What the label can tell you

**D9 / G1 / 00 00** means this fixed fixture, this one grant, retired, positive light evidence. It is a local record on a trusted path. Copying the text produces the same characters. It cannot establish which model, operating system or person made a request.

A next prototype that needs independently checkable attribution would separate these jobs.

| Job | Evidence or control needed | Limit |
| --- | --- | --- |
| Identify the boundary | Provision a device identity under independent custody and use a hardware root of trust outside the host. | A source number is only a routing label. |
| Identify software | Measure the boot chain and the loaded artifact and configuration at a trusted boundary. Bind the requesting session to what was measured. | Boot identity by itself cannot establish the provenance of every runtime request. |
| Identify the request | Bind the exact action and parameters, target, independent grant, fresh operation identifier and outcome to one protected record. | Old records must remain distinguishable across resets, upgrades and replacements. |
| Verify later | Use established attestation tooling and an independent verifier with freshness checks and a protected record of prior acceptances. | A valid report is evidence. The human grant still controls the physical path. |
| Account for the world | Preserve separate observations of retirement, sensed effect and unknown outcome. Test for missed and spurious light. | A trustworthy digital statement can still describe a faulty sensor. |

This division follows the roles in [RFC 9334, Remote ATtestation procedureS](https://www.rfc-editor.org/rfc/rfc9334.html#section-3) and its [freshness discussion](https://www.rfc-editor.org/rfc/rfc9334.html#section-10). See also [NIST on hardware roots of trust](https://csrc.nist.gov/glossary/term/hardware_root_of_trust). These are requirements for a later design. No keys, signing, measured boot or attestation are implemented here.

## The smallest load worth protecting

The controller shuts down with the main supply. Only the observer and its local record consume reserve power. For a cut exactly at the light edge the worst remaining work in this schedule is the whole chain below. Each current gets an additional 0.010 mA allowance.

| Stage | ms | Total stage mA before allowance |
| --- | ---: | ---: |
| Qualify a latched edge | 0.250 | 6 |
| Logic | 0.025 | 3 |
| Program observation | 0.800 | 10 |
| Verify | 0.050 | 3 |

All values are hypothetical. The initial 3.30 V supply has a 2.70 V operating floor and effective capacitance $0.8C$. A linear constant-current model checks every stage end against the floor, including each resistive drop. For stage current in mA and cumulative charge in µC, $V=3.30-Q/(0.8C)-IR/1000$. It takes **1.125 ms and 9.73625 µC** to complete this path. The write is often the lowest voltage. A hit at the floor counts as failure. [Eaton gives the discharge relation](https://www.eaton.com/us/en-us/products/electronic-components/topics/supercapacitor-applications-guide.html).

With 0.30 Ω total resistance, 10 µF fails during the write and 22 µF reaches the end with a minimum of 2.746 V. These are illustrative values. A switching converter, a changing input current, a second outage during recharge, leakage through other pins, incomplete isolation or temperature-dependent capacitance requires a different envelope. [Murata describes capacitance changes under DC bias](https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0005).

## What could we build it from?

**Baseline.** I would use a silicon logic gate and an independently supervised memory path for the reference experiment. A separate normally disabled output switch loses permission on any loss of qualification. Voltage and timing qualification are different measurements. A [voltage supervisor with a window watchdog](https://www.ti.com/product/TPS3850) illustrates gross fault monitoring. It does not establish a picosecond sampling bound. Test supply separation and recovery before changing materials.

**Graphene reserve.** A [published edge-oriented graphene on carbon nanofiber experiment](https://link.springer.com/article/10.1007/s40820-017-0162-4) reports 0.16 mF/cm² at 120 Hz, area-specific series resistance 0.28 Ω·cm² and a 3 V organic-cell filtering demonstration. The article uses electrode and cell conventions. For this imagined layout we explicitly assign **80 µF/cm² per full cell**, half the quoted capacitance density, as a design assumption. We borrow the resistance figure as a target per cell. Neither number is a qualified value for these pulses.

Imagine identical, independently insulated cells, two in series per pair, with $n$ pairs in parallel, stacked over area $A$ cm². Each cell sees 1.65 V only under perfect balance. Use a further 0.20 Ω common path. Then

$$
C_{\rm nominal}=80 A n/2\ \mathrm{µF},\qquad R=0.20+2(0.28)/(A n)\ \Omega .
$$

| 5 mm × 5 mm footprint | Active cells | Nominal µF | Ω | Model result |
| --- | ---: | ---: | ---: | --- |
| Two pairs | 4 | 20 | 1.32 | Below the floor during the write |
| Three pairs | 6 | 30 | 0.947 | Minimum 2.891 V, verified |

The drawing counts complete electrochemical cells. Each needs electrodes, separation, containment and connections. The shared footprint excludes borders, contacts and balancing circuitry. The example keeps leakage fixed across stack sizes, ignores inductance and assumes full precharge. A filtering measurement at 120 Hz gives no assurance of the usable capacitance in a 0.8 ms write. Characterize impedance, imbalance, leakage, packaging, current density and repeated pulse response before treating the comparison as physical.

**Two-dimensional gates.** Ordinary monolayer graphene lacks a useful off-state band gap for this switch. Use it first as a conductor or storage electrode. [Wang and colleagues demonstrated bilayer MoS₂ inverter and NAND circuits](https://arxiv.org/abs/1208.1078). [A separate memory experiment](https://www.nature.com/articles/ncomms12725) used a MoS₂ channel, hexagonal boron nitride insulator and graphene floating gate. These suggest two research coupons, a logic inverter chain and a nonvolatile observation cell. Keep the silicon disconnect independent while comparing them. A high on/off ratio alone says nothing about an interrupted write, retention across voltage ramps or isolation of adjacent records.

## The next bench

Measure the input rail, qualification signal, seal completion, light at the load, sensor latch and observation completion on a common time base. Use a separate calibrated observer and a fully synthetic load. Compare the ordinary reserve and stack at equal delivered voltage under the measured write pulse. Include deliberately missed short flashes and separate host resets. Mark a trial inconclusive if reference timing or the source of a light pulse is unclear.

## Unresolved

Which observation can survive both loss of main power and a missed short flash? What additional durable state makes a later grant safe to distinguish from a delayed report about G1? How do we bind a verified runtime request to the exact physical route while keeping an observer incapable of authorizing it?
