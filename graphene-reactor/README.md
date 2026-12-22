# Graphene Forge · Rotating collector

[**Illustrated design guide**](design/README.md) · [Open questions](design/README.md#open-questions) · [Guide to the calculations](design/MAP.md)

How should a copper drum rotate between carbon pulses to keep the hottest patch as cool as possible while giving every patch the same dose?

Download or clone the repository, extract the folder, then open [reactor-lab/index.html](reactor-lab/index.html) in a current browser. Keep the folders together. The lab runs locally with no build, server or network. GitHub displays HTML as source.

## Three experiments

1. **Optimize → Patch J.** At a 150° plume width and a cooling half-life of three pulse intervals, a 30° advance gives patch J five consecutive hits. A 150° advance spreads the hits across pulses 3, 5, 8, 10 and 12. The largest heat index falls from 0.664102 to 0.470047, a **29.22% reduction**. Every patch finishes with one unit of dose. Open the winner in Reactor to follow a patch. Compare can load [the example pair](patch-j.json) with **Open JSON**.
2. **Optimize → 300° puzzle.** The centered 150° advance beats 60° by just 0.20% at the same cooling rate. Open [What patch G hides](patch-g/Patch-G.html) and switch to **24 half-patches**. The 60° advance wins. Only the scale of the reading has changed. The 24-pulse experiment farther down that page also changes the pulse count.
3. **[Move the first pulse](half-a-patch/Half-a-Patch.html).** Keep the 12 patches. Sweep the first plume center toward the next patch. At a half-life of three intervals, the +150° run reaches its lowest peak near a shift of 9.88805° and ties the 60° run near 12.27339°. Reverse the direction to see a different tie.

## Scope

The model starts cold. A uniform plume delivers one unit instantaneously at each of 12 equally spaced pulses. Each patch takes its share by angular overlap. Its previous heat index decays by a factor of 2^(−1/h) per interval, then the new dose adds to that reading. The objective is the largest reading across all patches and all pulses. Every patch must receive the same cumulative dose.

These are comparisons within a geometric model with independent cooling. Heat is relative. Conduction, finite pulse duration, chemical reactions, film quality and measured temperature remain outside the calculation. Changing the averaging scale or initial alignment can change the optimum.

## Reproduce the results

Use Python 3.9 or later with the standard library. Run these commands from this directory.

```sh
python analysis/check.py
python patch-g/check_rotation.py
python half-a-patch/check_phase.py
```

| Study | Argument | Check |
| --- | --- | --- |
| [Centered plume](analysis/PROOF.md) | Exact angle intervals and heat polynomial ordering for 12 widths and positive finite half-lives | [Checker](analysis/check.py) and [2,880 runs](analysis/sweep.csv) |
| [Spatial resolution](patch-g/Rotation-Proof.md) | Two thermometers, a general pointwise bound and the separate 24-pulse crossover | [Checker](patch-g/check_rotation.py) |
| [Initial alignment](half-a-patch/the-middle.md) | Derivation of the optimum shift and both directional ties | [30,672 numerical comparisons](half-a-patch/check_phase.py) |

To regenerate the table in a new file, run `python analysis/check.py replay.csv`. The browser optimizer displays six decimal places. Its CSV export retains full floating-point values for the chosen width and half-life.

## Origin and data

Christopher D. Pang developed the rotating collector concept. Hearthline Engineering built Graphene Forge. Chat Hearthline contributed the rotation optimizer, proofs, checkers and companion studies. This focused edition contains the drum, optimizer and run comparison. The sweep comes entirely from the equations above. The browser stores saved runs locally when available. Export JSON to retain a copy.

The original Forge workspace also explored atomic trajectories and Raman spectra separately. Those instruments and datasets are independent of the drum and are omitted here. Their sources were Di Zhang’s [trajectory files](https://doi.org/10.6084/m9.figshare.24591774.v2) for [Zhang et al., Figure 2](https://doi.org/10.1038/s41467-023-44525-z) and [Ferrari et al., Figure 2a](https://arxiv.org/abs/cond-mat/0606284).
