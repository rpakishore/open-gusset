# open-gusset

[![CI](https://github.com/rpakishore/open-gusset/actions/workflows/ci.yml/badge.svg)](https://github.com/rpakishore/open-gusset/actions/workflows/ci.yml) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25019868.svg)](https://doi.org/10.5281/zenodo.25019868)

An open finite element (FE) model of steel gusset plates in compression, checked against physical tests.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/hero-dark.gif">
  <img alt="GP1 gusset plate bending out of plane as the load rises, beside its load-shortening curve climbing to the peak" src="docs/media/hero.gif">
</picture>

## What it does

- Builds a parametric gusset plate, meshes it in Gmsh and solves it in CalculiX. Each plate gets an elastic buckling run, then a nonlinear run that starts from the buckled shape.
- Checks itself against 22 gusset plate tests from two University of Alberta test programmes, with every setting fixed before the runs.
- Runs the usual hand method on every plate (Whitmore section, Thornton strip, CSA S16 column curve) and trains a small surrogate model on the elastic buckling load.

## Results

The 22 tests come from Yam and Cheng, Structural Engineering Report 194 (SER 194, 1993), and from S.Z. Hu's thesis (1987), both University of Alberta. The [protocol](docs/validation-protocol.md) fixed how each test is modelled before any new test ran.

| Tests | Plates | Count | FE mean absolute error | FE within 10% | Hand method / test |
|---|---|---|---|---|---|
| SER 194 GP, 45 deg brace | 500 x 400, 6.5 to 13.3 mm | 6 | 5.9% | 5 | 0.59 |
| SER 194 SP, 45 deg brace | 850 x 700, 9.8 and 13.3 mm | 4 | 19.9% | 1 | 0.68 |
| SER 194 AP, 30 deg brace | 500 x 400, 6.5 to 13.3 mm | 3 | 20.7% | 0 | 0.68 |
| SER 194 MP3B | 500 x 400, 6.5 mm | 1 | 10.6% | 0 | 0.54 |
| Hu, thin plates | 850 x 550 and 850 x 700, 3.11 and 6.7 mm | 8 | 74.7% | 1 | 0.93 |
| **All** | | **22** | **35.7%** | **7** | 0.74 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/validation-dark.png">
  <img alt="Predicted vs measured capacity for 22 tests: SER 194 FE points near the diagonal, Hu FE points well above it, hand-method points mostly below" src="docs/media/validation.png" width="520">
</picture>

The model is good on Yam and Cheng's plates, with 13.4% mean absolute error on all 14 and 5.9% on the GP plates. It fails on Hu's tests, where it overpredicts by 6% to 157%. Hu traced the same gap in his own FE to rotation, slip and yielding at the splice plates, which this model treats as rigid ([validation](docs/validation.md)).

| Measure | Value |
|---|---|
| FE mean absolute error, 22 tests | 35.7% (7 within 10%, 11 within 15%) |
| FE mean absolute error, 14 SER 194 tests | 13.4% (6 within 10%, 10 within 15%) |
| Hand method / test load | 0.74 on average, 0.63 on SER 194, 1.00 or more for three of Hu's tests |
| Hand method / FE capacity, 50 synthetic plates | 0.63 on average (coefficient of variation 0.16) |
| Surrogate error on elastic buckling load Pcr, 50 plates not used in training | 2.89% (hand method: 69.8%) |
| CPU time per nonlinear model, coarse mesh, one core of an Intel i7-12700 | 1.3 to 3.4 min, median 2.2 (6 plates timed) |

"Synthetic plates" are generated plates spread over a range of sizes, thicknesses and angles. See [method](docs/method.md).

## Where not to trust it

> [!WARNING]
> Research code. Do not use it for design.

| Situation | What happens |
|---|---|
| Slender plates with a flexible splice or brace end (Hu's tests) | The FE overpredicts capacity by up to 157%. This is the unsafe direction. |
| Same plates, hand method | It reaches 1.00 to 2.07 times the test load on three of Hu's tests, also unsafe |
| Yam and Cheng's compact plates | The FE is within 15% on 10 of 14 tests. The hand method is conservative on all 14. |

The model treats the brace footprint as rigid. Where the real splice rotates, slips or yields, the model is stiffer and stronger than the test. See [validation](docs/validation.md).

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
GP1 (mid): FE Pu 2037 kN vs test 1956 (+4.2%), Pcr 17201, S16/Thornton 1175 (pub 1142.0), ...
```

"mid" is the brace axis through the chamfer midpoint. Pcr is the elastic buckling load in kN, and "pub" is the hand-method value published in SER 194. Run the tests with `uv run pytest`; tests that need `ccx` skip when it is not installed, and tests that need Gmsh skip when `import gmsh` fails.

## Docs

| Page | What is in it |
|---|---|
| [How the model works](docs/method.md) | Geometry, mesh, boundary conditions, the two analyses, the synthetic plates |
| [Validation](docs/validation.md) | The 22 tests, errors by regime, where the model fails, where the brace axis runs |
| [Validation protocol](docs/validation-protocol.md) | How each test is modelled and scored, fixed before the runs |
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

- The model overpredicts Hu's thin-plate tests by 6% to 157%. Do not trust it where the splice or brace can rotate or slip.
- SER 194 does not draw the brace axis. The model follows Hu's drawing and Yam and Cheng's own FE mesh; the other candidate axis moves single SER 194 tests by up to 16 percentage points.
- Six tests (SP1R, SP2R and Hu's four Fixed tests) were second tests on plates already buckled once. The model reads them 6% to 101% high.
- 15 of the 50 synthetic plates end on a yield plateau rather than a peak, so their capacity is a lower bound.
- The surrogate predicts elastic buckling only, on a narrow family of plates.

## License and citation

Code: [MIT](LICENSE). Data in `data/`: [CC BY 4.0](data/LICENSE).

To cite this work, use [CITATION.cff](CITATION.cff) or the DOI [10.5281/zenodo.25019868](https://doi.org/10.5281/zenodo.25019868), which always points at the latest version. Also cite the tests: Yam, M.C.H. and Cheng, J.J.R. (1993), *Experimental Investigation of the Compressive Behavior of Gusset Plate Connections*, Structural Engineering Report No. 194, University of Alberta; and Hu, S.Z. (1987), *Compressive Behavior of Gusset Plate Connections*, MSc thesis, University of Alberta.
