# Changelog

## [Unreleased]

- Validation widened from 5 to 22 tests: the SER 194 tests with restraint, the 30 deg AP tests and MP3B, and Hu's (1987) eight thin-plate tests. A protocol fixed how each test is modelled and scored before any new run.
- The brace axis of the test specimens now runs through the chamfer midpoint, as Hu's drawings and Yam and Cheng's own FE mesh show. The corner axis stays as a sensitivity run.
- New results: 13.4% mean absolute error on the 14 SER 194 tests, 74.7% on Hu's 8 tests, 35.7% overall. The model overpredicts Hu's tests by 6% to 157%.
- Pinned brace end (`brace_rot="free"`) as a sensitivity option.
- Specimen outlines are one parametric chamfered rectangle; tests check them against the published Whitmore loads, Dowswell's Thornton lengths and the drawn bolt end distances.
- New figure: FE error by regime.

## [0.1.0] - 2026-12-09

First public release.

- Parametric finite element model of a steel gusset plate in compression: geometry and quad shell mesh in Gmsh, an elastic buckling run and a nonlinear run seeded with buckling mode 1 in CalculiX 2.21.
- Validation against the five gusset plate tests in Yam and Cheng (1993), University of Alberta Structural Engineering Report 194: mean absolute error 4.8% on peak load, with no tuning.
- Hand method (Whitmore section, Thornton strip, CSA S16 column curve) run on every plate.
- Dataset of 250 synthetic plates in `data/`, licensed CC BY 4.0: 200 with elastic buckling results and 50 with nonlinear results and load-shortening curves, plus the specimen runs and CPU timings.
- Surrogate demo: a small neural network that predicts the elastic buckling load.
- One script per figure in `docs/media/`, plus `scripts/tables.py`, which prints every number in the docs.
- Tests for the hand method, mesh determinism, CalculiX output parsers and inputs, and an end-to-end elastic buckling check of specimen GP1.
- Continuous integration on GitHub Actions (Ubuntu 24.04, CalculiX 2.21).
