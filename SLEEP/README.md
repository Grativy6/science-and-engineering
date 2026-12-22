# SLEEP · The cost of changing shape

**Could life have started asleep?** The SLEEP proposal asks if prebiotic material could stay available for another round of chemistry by changing shape during environmental fluctuations. This notebook tests one part of the idea. Can an ability to change shape help the original material survive?

This offline notebook studies one extension of Christopher D. Pang’s *Stable, Low-energy, Environmentally Equilibrating Polymers*, v0.2, 17 September 2026, especially sections 8.1–8.4. Pang proposed SLEEP and its avoided-damage criterion. Hearthline (AI assistant) developed this illustrative two-state calculation, software and checks in response to his question. These calculations are separate from the original paper. They use invented rates and have no fitted molecule, experimental data or physical time calibration.

## Try it

Download [SLEEP-Crossover.html](SLEEP-Crossover.html) with GitHub’s **Download raw file** button and open the saved file in a browser. It is self-contained. With the defaults, step from cycle 5 to cycle 6. Change **50/50 start** to **Settled mix** to remove the initial head start. Select **Free switching** to see when the losing region disappears. Reset restores all defaults.

The top plot shows the long-run advantage at each phase length. **Loss ceiling** shows the largest destructive loss probability per attempt the strategy can tolerate at break-even. The bottom plot directly propagates surviving amounts for a finite run. Positive log ratios favor switching. The two survival percentages are fractions of the original material and any relative advantage compares the larger surviving amount to the smaller.

## Main result

With k = 1, matched loss rate 0.01, mismatched loss rate 0.11 and a 0.05 chance of loss on each attempted switch, the long-run tie is at h = 2.5560677201 time units in each environment. A cycle has two phases. Shorter phases favor staying fixed and longer phases favor switching.

At h = 2.4, an equal starting mix gives the following result. The observation horizon changes while the timing and loss probability stay fixed.

| Full cycles | Total time | Switching intact | Fixed intact | Break-even loss per attempt |
|---:|---:|---:|---:|---:|
| 5 | 24.0 | 23.8887% | 23.6928% | 5.0983% |
| 6 | 28.8 | 17.7463% | 17.7639% | 4.9902% |
| Long-run rates | — | — | — | 4.4723% |

There is another way to read the threshold. With these rates, switching pays whenever the surviving population spends, on average, less than **one third** of the time mismatched. The average is the time integral of the instantaneous mismatched fraction among survivors divided by elapsed time.

The fresh sample is 50% matched. The repeating composition is only 7.4787% matched immediately after each environmental change. The early advantage fades when expressed per unit time. See the [derivation](derivation.md) for the exact formula, direction of the possible reversal, scaling, and boundary cases.

## Reproduce

A Python 3.10+ interpreter with NumPy and SciPy is enough to reproduce the numerical checks. Run from a writable extracted copy of this folder.

```sh
python -m pip install numpy scipy
python verify_sleep.py
```

The script recalculates both CSV files in this folder. The default checks intentionally pin the example rates and outcomes. For other settings use the notebook or import `Rates` and the functions into a separate script. The checked run is in [reference-output.txt](reference-output.txt).

- `sleep_cycles.csv` compares 120 **separate** runs of total length 24 with varying phase length h = 12/n. The fixed fraction is the same in every row.
- `sleep_horizon.csv` follows **one timing**, h = 2.4, from 1 through 120 complete cycles. Each row uses elapsed time 4.8n. It includes the finite loss ceiling and both starting mixtures.
- `model.js` is the numerical core embedded in the HTML. It solves a dwell in matched and mismatched coordinates, swaps labels and renormalizes. It uses a separate long-run expression. The Python reference keeps physical A/B labels and uses two matrix exponentials in each complete period.
- `check_model.cjs` is an optional cross-check against the Python CSVs. Run `node check_model.cjs` from this folder with Node.js 18 or later.
- The notebook's own **Export CSV** includes 1,200 long-run rows, current settings and 120 rows for each timing and initial mixture combination. Its probabilities and surviving fractions use 0 to 1. The natural-log columns retain information when survival is small. The selected lower row can differ from the upper controls when total time is fixed. In the break-even phase column, `tie` denotes all phases tied, `switch` denotes switching always favored, and `fixed` denotes fixed always favored.

These comparisons check the implementation under the stated assumptions. The model addresses retention only. It does not test whether the material is chemically useful, whether it can propagate, or how life arose.

The companion uses DM Sans, DM Mono and Fraunces. Each font’s SIL Open Font License is embedded in the HTML. Pang’s original v0.2 manuscript is separately marked CC BY 4.0.
