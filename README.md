# open-gusset

[![CI](https://github.com/rpakishore/open-gusset/actions/workflows/ci.yml/badge.svg)](https://github.com/rpakishore/open-gusset/actions/workflows/ci.yml) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25019868.svg)](https://doi.org/10.5281/zenodo.25019868)

An open finite element (FE) model of steel gusset plates in compression, checked against physical tests.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/hero-dark.gif">
  <img alt="GP1 gusset plate bending out of plane as the load rises, beside its load-shortening curve climbing to the peak" src="docs/media/hero.gif">
</picture>

## What it does

- Builds a parametric gusset plate, meshes it in Gmsh and solves it in CalculiX. Each plate gets an elastic buckling run, then a nonlinear run that starts from the buckled shape.
- Reproduces five gusset plate tests from the University of Alberta with no tuning.
- Runs the usual hand method on every plate (Whitmore section, Thornton strip, CSA S16 column curve) and trains a small surrogate model on the elastic buckling load.

## Results

The five tests are from Yam and Cheng, Structural Engineering Report 194 (SER 194), University of Alberta, 1993. GP plates are 500 x 400 mm and SP plates 850 x 700 mm.

| Specimen | t (mm) | Test peak load (kN) | FE peak load Pu (kN) | FE vs test | Hand method (kN) |
|---|---|---|---|---|---|
| **GP1** | 13.3 | 1956 | 1888 | **-3.5%** | 1157 |
| GP2 | 9.8 | 1356 | 1344 | -0.9% | 826 |
| GP3 | 6.5 | 742 | 649 | -12.6% | 414 |
| SP1 | 13.3 | 1606 | 1690 | +5.3% | 1201 |
| SP2 | 9.8 | 1010 | 994 | -1.6% | 648 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/validation-dark.png">
  <img alt="Predicted vs measured capacity: FE points near the diagonal, hand-method points well below" src="docs/media/validation.png" width="520">
</picture>

| Measure | Value |
|---|---|
| FE mean absolute error, 5 tests | 4.8% (4 of 5 within 10%) |
| Hand method / test load | 0.63 on average |
| Hand method / FE capacity, 50 synthetic plates | 0.63 on average (coefficient of variation 0.16) |
| Surrogate error on elastic buckling load Pcr, 50 plates not used in training | 2.89% (hand method: 69.8%) |
| CPU time per nonlinear model, coarse mesh, one core of an Intel i7-12700 | 1.3 to 3.4 min, median 2.2 (6 plates timed) |

"Synthetic plates" are generated plates spread over a range of sizes, thicknesses and angles. See [method](docs/method.md).

## The plate

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/gusset-anatomy-dark.svg">
  <img alt="GP1 plate showing brace axis, bolt group, rigid footprint, Whitmore section and Thornton lengths" src="docs/media/gusset-anatomy.svg" width="560">
</picture>

## Quickstart

You need Linux (or WSL), [uv](https://docs.astral.sh/uv/) and CalculiX 2.21, which Ubuntu 24.04 and later ship as `calculix-ccx`. Its executable is `ccx`. Gmsh installs with the Python packages, but on Linux without a desktop its Python wheel also needs the system GL and X libraries `libglu1-mesa`, `libxcursor1`, `libxft2` and `libxinerama1`.

```bash
sudo apt install calculix-ccx libglu1-mesa libxcursor1 libxft2 libxinerama1   # no root? see docs/calculix-notes.md
git clone https://github.com/rpakishore/open-gusset && cd open-gusset && uv sync
uv run python -m open_gusset.specimens GP1 --coarse    # about 2 minutes on one core
```

`--coarse` uses the 16 mm mesh behind the results above. The first line of output:

```
GP1: FE Pu 1888 kN vs test 1956 (-3.5%), Pcr 11546, S16/Thornton 1157 (pub 1142), ...
```

Pcr is the elastic buckling load in kN, and "pub" is the hand-method value published in SER 194. Run the tests with `uv run pytest`; tests that need `ccx` skip when it is not installed, and tests that need Gmsh skip when `import gmsh` fails.

## Docs

| Page | What is in it |
|---|---|
| [How the model works](docs/method.md) | Geometry, mesh, boundary conditions, the two analyses, the synthetic plates |
| [Validation](docs/validation.md) | The five tests, load-shortening curves, where the brace axis runs, sensitivity |
| [Hand method vs FE](docs/hand-method.md) | Whitmore, Thornton and CSA S16 against FE and tests |
| [Surrogate demo](docs/surrogate.md) | A small neural network that predicts the elastic buckling load |
| [CalculiX notes](docs/calculix-notes.md) | Keywords that misbehaved, how the model avoids them, and a no-root install |
| [Sources](docs/sources.md) | Every test number and the page it comes from |

## Repository

| Path | Contents |
|---|---|
| `src/open_gusset/` | Model, hand method, test specimens, case sampler, batch runner, surrogate |
| `data/` | 250 input cases, FE results with load-shortening curves, specimen runs |
| `scripts/` | One script per figure in `docs/media/`, plus `tables.py`, which prints every number in the docs |
| `tests/` | Hand-method, mesh and output-parser tests |

## Limits

> [!CAUTION]
> Research code. Not for design.

- SER 194 does not say where the brace axis runs, so the model infers it. A different choice moves single specimens by up to 11 percentage points.
- 15 of the 50 synthetic plates end on a yield plateau rather than a peak, so their capacity is a lower bound.
- The surrogate predicts elastic buckling only, on a narrow family of plates.

## License and citation

Code: [MIT](LICENSE). Data in `data/`: [CC BY 4.0](data/LICENSE).

To cite this work, use [CITATION.cff](CITATION.cff) or the DOI [10.5281/zenodo.25019868](https://doi.org/10.5281/zenodo.25019868), which always points at the latest version. Also cite the tests: Yam, M.C.H. and Cheng, J.J.R. (1993), *Experimental Investigation of the Compressive Behavior of Gusset Plate Connections*, Structural Engineering Report No. 194, University of Alberta.
