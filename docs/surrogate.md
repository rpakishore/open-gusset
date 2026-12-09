# Surrogate demo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/surrogate-parity-dark.png">
  <img alt="Predicted vs FE elastic buckling load on 50 held-out plates, log-log. Surrogate points hug the diagonal; hand-method points scatter widely." src="media/surrogate-parity.png" width="600">
</picture>

| Predictor of the elastic buckling load Pcr | Mean absolute error on 50 test plates |
|---|---|
| **Surrogate, log inputs** | **2.89%** (90th percentile 6.5%, worst 13.2%) |
| Same network on raw inputs | 10.2% (worst 94%) |
| Hand method, Thornton strip, K = 0.65 | 69.8% |

A surrogate is a fast stand-in for the FE model, here a small neural network (a multilayer perceptron, MLP). It returns Pcr from five plate parameters without running Gmsh or CalculiX.

> [!WARNING]
> This is a demo, not a design tool. It predicts elastic buckling only, on a narrow family of corner gussets, from 150 training plates.

## Data

- 200 FE elastic buckling runs of synthetic plates: [`data/runs/elastic.jsonl`](../data/runs/elastic.jsonl). Each row has an id from e000 to e199.
- The split was fixed before training. Plates e000 to e149 train the network and e150 to e199 test it.
- Pcr spans 305 kN to 206 MN.

## Model

| Item | Choice |
|---|---|
| Inputs | log t, log W, log L1, brace angle, and 1 or 0 for clamped or pinned frame edges; each scaled to mean 0, standard deviation 1 |
| Output | log Pcr, scaled the same way |
| Network | Two hidden layers of 32 units, fitted with L-BFGS, L2 penalty alpha = 0.01 |
| Ensemble | The mean of 10 networks with random seeds 0 to 9 |
| How the layout was picked | 5-fold cross-validation on the 150 training plates, over 6 candidate layouts |

Because Pcr covers almost three orders of magnitude, the network works on logarithms. The same layout on raw inputs has a worst test error of 94%.

Code: [`src/open_gusset/surrogate.py`](../src/open_gusset/surrogate.py), built on scikit-learn.

## Reproduce

```bash
uv run python -m open_gusset.surrogate data/runs/elastic.jsonl data/runs/nonlinear.jsonl --out summary.json
```

The seeds are fixed, so this gives 2.89% again on this repo's pinned package versions. The same command recomputes the hand-method and nonlinear comparisons in [`summary.json`](../data/runs/summary.json).

## Limits

- It predicts Pcr, not the capacity Pu that design needs. There are 50 nonlinear runs, and no Pu surrogate has been tried on them.
- All plates have the work point at the corner, a connection length tied to W, one steel grade and a sway brace end.
- The worst test plate is 13.2% off, so single predictions can miss by more than the average suggests.
