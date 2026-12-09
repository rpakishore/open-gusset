# Changelog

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
