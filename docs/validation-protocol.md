# Validation protocol, version 2

| Fixed before any new run | Value |
|---|---|
| Tests modelled | 22, the first five (GP1 to GP3, SP1, SP2) plus 17 new ones from two University of Alberta test programmes |
| Brace axis | Primary run through the chamfer midpoint. Sensitivity run through the plate corner, SER 194 plates only |
| Mesh | 16 mm for 500 x 400 plates and 20 mm for 850 mm wide plates (the planned size x 1.6, as in version 1) |
| Imperfection | Buckling mode 1, scaled so its largest out-of-plane offset is Lavg / 100 |
| Steel | Elastic-perfectly plastic at the measured Fy and E of each plate thickness |
| Frame edges | Clamped |
| Brace footprint | Rigid, covering the bolt group, its end distances and the splice width |
| Capacity | Peak load of the nonlinear run |
| Tuning | None. No setting changes for any single test |

This page was committed before any run of the 17 new tests. The five version 1 runs already existed, for both brace axes, in [`coarse-mesh-both-axes.jsonl`](../data/specimens/coarse-mesh-both-axes.jsonl). Lavg is the average Thornton length ([method](method.md)), and every source value with its page is in [sources](sources.md).

## The tests

| Tests | Report | Plate (mm) | t (mm) | Brace | Brace end | Outline rule |
|---|---|---|---|---|---|---|
| GP1, GP2, GP3 | SER 194 | 500 x 400 | 13.3, 9.8, 6.5 | 45 deg | Sway | GP |
| SP1, SP2 | SER 194 | 850 x 700 | 13.3, 9.8 | 45 deg | Sway | SP |
| GP1R, GP2R, GP3R | SER 194 | 500 x 400 | 13.3, 9.8, 6.5 | 45 deg | Held out of plane | GP |
| SP1R, SP2R | SER 194 | 850 x 700 | 13.3, 9.8 | 45 deg | Held out of plane | SP |
| AP1, AP2, AP3 | SER 194 | 500 x 400 | 13.3, 9.8, 6.5 | 30 deg | Sway | AP |
| MP3B | SER 194 | 500 x 400 | 6.5 | 45 deg | Sway | GP |
| C1, C2 Free | Hu 1987 | 850 x 550 | 6.7, 3.11 | 45 deg | Sway | HC550 |
| C3, C4 Free | Hu 1987 | 850 x 700 | 6.7, 3.11 | 45 deg | Sway | HC700 |
| C1 to C4 Fixed | Hu 1987 | as above | as above | 45 deg | Held out of plane | as above |

SER 194 is Yam and Cheng (1993) and SER 207 their 1994 analysis of the same tests. Hu 1987 is S.Z. Hu's MSc thesis, the test programme behind SER 153. In SER 194, R marks the tests "with restraint", AP the 30 deg brace and MP the tests with beam and column moments; MP3B is the MP plate tested with zero moment.

Sway means the brace end moves out of plane relative to the clamped frame edges but does not rotate. This matches the SER 194 tests "without restraint" and Hu's Free tests. Held out of plane (`brace="nonsway"` in the code) also fixes that translation, as in the tests "with restraint" and Hu's Fixed tests.

## Outline rules

Each plate is a rectangle with the beam edge along x and the column edge along y, so 500 x 400 is x by y. One chamfer cuts the corner opposite the frame, perpendicular to the brace axis.

| Rule | Plate | Chamfer, along x and y | Bolts | First row to chamfer | Last row to splice end | Splice width |
|---|---|---|---|---|---|---|
| GP | 500 x 400 | 125, 125 | 2 lines 68 apart, 4 rows 70 apart | 50 | 50 | 148 |
| SP | 850 x 700 | 125, 125 | 2 lines 68 apart, 6 rows 70 apart | 50 | 50 | 148 |
| AP | 500 x 400 | 125, 216.5 | 2 lines 68 apart, 4 rows 70 apart | 50 | 50 | 148 |
| HC550, HC700 | 850 x 550, 850 x 700 | 130, 130 | 2 lines 135 apart, 6 rows 75 apart | 36 | 36 | 185 |

All lengths in mm, measured along the brace axis for the two end distances. The code, `OUTLINES` in [`specimens.py`](../src/open_gusset/specimens.py), is what runs.

## Brace axis

| Evidence | Points to |
|---|---|
| Hu Fig. 3.1 draws the axis through the bolt group and the chamfer midpoint | Chamfer midpoint |
| Yam and Cheng's own FE mesh of the GP plates (SER 207 Fig. 2.2) puts the bolt group in the middle of the chamfer | Chamfer midpoint |
| With the corner axis, one SP first-row bolt falls 1.2 mm outside the plate, and on Hu's plates bolts fall 32 to 107 mm outside | Chamfer midpoint |
| Dowswell (2006) gives Hu's C3 and C4 a Thornton length of 14.50 in.; the chamfer-midpoint axis gives exactly that | Chamfer midpoint |
| The published SER 194 Thornton loads match the corner axis better for GP1, GP2, SP1 and SP2 | Corner |

Version 1 put the axis through the plate corner. Version 2 puts it through the chamfer midpoint for every test, which raises the mean absolute error of the first five from 4.8% to 6.0% (the version 1 runs).

Every SER 194 test also runs with the corner axis, and both sets of statistics are reported. Hu's plates run on the drawn axis only, since the corner axis puts their bolts outside the plate.

## Run control

- The brace end shortens by 4 Fy Lavg / E, and at least 1 mm, as in version 1.
- A run whose load still rises at its last point is repeated once with 3 times that shortening. The repeat gives the capacity, and the first run is kept in the record.
- A run that stops before the load falls keeps its largest load. It counts in the statistics, flagged as not a limit point, and is not rerun with other settings.

## Scoring

Error = FE peak / test peak - 1. For each group below and for all 22 tests, report the mean of FE / test, the coefficient of variation (COV) of FE / test, the mean absolute error, and the count within 10% and within 15%. The hand method gets the same numbers on every test: Whitmore section, Thornton strip with effective length factor K = 0.65 (as in SER 194), CSA S16 column curve.

| Regime | Groups |
|---|---|
| Brace end | Sway; held out of plane |
| Brace angle | 45 deg; 30 deg (AP) |
| Thickness | Thin, t of 6.7 mm or less (6.5, 6.7, 3.11); thick, 9.8 and 13.3 mm |
| Series | GP; SP; AP; MP3B; Hu |
| Specimen history | First test on the plate; second test on a plate already buckled once (SP1R, SP2R, Hu's four Fixed tests) |

## Excluded tests

| Tests | Why |
|---|---|
| MP1, MP2, MP3, MP3A (SER 194) | Beam and column moments were applied. A model with clamped frame edges has no beam or column to carry them, and Yam and Cheng had to model the frame to analyse them (SER 207). |
| EP1, EP2, EP3 (SER 194) | Eccentric loading through a one-sided splice. They failed by yielding of the splice member, which a rigid footprint cannot show. |
| Hu E5, E6 (3 tests on each plate) | Eccentric loading. They failed by bending of the splice plates. |
| Rabinovitch and Cheng (1993) | Cyclic tests of brace and gusset together, and the report is not in hand |
| Walbridge et al. (1998) | FE models, not tests |

## Expected weak spots, written down in advance

- In the SER 194 tests with restraint, the brace end still moved out of plane because the brace web bent about the tension rods. Full restraint in the model may read high.
- SP1R and SP2R, and Hu's Fixed tests, were run on plates already buckled once and then straightened. Their out-of-flatness is larger than Lavg / 100, so the model may read high.
- AP and MP3B were tested in the second test frame. Yam and Cheng modelled its beam and column for these specimens, so clamped edges may overstate the stiffness.
- Hu's Free tests stopped when the frame reached its 50 mm roller travel or the load fell, so a test peak may sit below the true capacity.
- Hu's 3.11 mm plates buckle elastically well below yield and then carry more load. Their capacity depends on post-buckling stiffness and on the imperfection.

## Sensitivity runs

Results outside these rules, such as strain hardening or another imperfection amplitude, are reported in their own section of [validation](validation.md), apart from the protocol results. The corner-axis runs are reported the same way.
