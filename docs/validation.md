# Validation: 22 Alberta tests

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/validation-dark.png">
  <img alt="Predicted vs measured capacity for 22 tests on log axes. SER 194 FE points sit near the diagonal; Hu FE points sit well above it; hand-method points mostly below." src="media/validation.png" width="600">
</picture>

| FE vs test, chamfer-midpoint axis | Tests | Mean FE / test | COV | Mean absolute error | Within 10% | Within 15% |
|---|---|---|---|---|---|---|
| All | 22 | 1.35 | 0.32 | 35.7% | 7 | 11 |
| Yam and Cheng, SER 194 | 14 | 1.12 | 0.12 | 13.4% | 6 | 10 |
| Hu (1987) | 8 | 1.75 | 0.28 | 74.7% | 1 | 1 |

FE / test is the FE peak load over the measured peak load, and COV is its coefficient of variation. The mean absolute error is the mean of |FE / test - 1|, and the last two columns count tests. Every test uses the brace axis through the chamfer midpoint, the [protocol](validation-protocol.md)'s choice, fixed before any of the 17 new tests ran.

The model reproduces the 14 SER 194 tests to 13% on average, and the six GP plates (500 x 400 mm, 45 deg brace) to 6%. It fails on Hu's thin-plate tests, where it overpredicts by 6% to 157%.

## Every test

| Test | Report | t (mm) | Brace end | Test (kN) | FE (kN) | FE vs test | Hand (kN) | Hand / test |
|---|---|---|---|---|---|---|---|---|
| GP1 | SER 194 | 13.3 | sway | 1956 | 2037 | +4.2% | 1175 | 0.60 |
| GP2 | SER 194 | 9.8 | sway | 1356 | 1476 | +8.9% | 855 | 0.63 |
| GP3 | SER 194 | 6.5 | sway | 742 | 734 | -1.1% | 447 | 0.60 |
| SP1 | SER 194 | 13.3 | sway | 1606 | 1794 | +11.7% | 1285 | 0.80 |
| SP2 | SER 194 | 9.8 | sway | 1010 | 1049 | +3.9% | 718 | 0.71 |
| GP1R | SER 194 | 13.3 | held | 2057 | 2100 (a) | +2.1% | 1175 | 0.57 |
| GP2R | SER 194 | 9.8 | held | 1487 | 1563 | +5.1% | 855 | 0.57 |
| GP3R | SER 194 | 6.5 | held | 790 | 902 | +14.2% | 447 | 0.57 |
| SP1R | SER 194 | 13.3 | held | 1760 | 2560 | +45.4% | 1285 | 0.73 |
| SP2R | SER 194 | 9.8 | held | 1477 | 1752 | +18.6% | 718 | 0.49 |
| AP1 (30 deg) | SER 194 | 13.3 | sway | 1720 | 2106 | +22.5% | 1181 | 0.69 |
| AP2 (30 deg) | SER 194 | 9.8 | sway | 1210 | 1550 | +28.1% | 865 | 0.71 |
| AP3 (30 deg) | SER 194 | 6.5 | sway | 728 | 812 | +11.6% | 460 | 0.63 |
| MP3B | SER 194 | 6.5 | sway | 821 | 734 | -10.6% | 447 | 0.54 |
| C1-Free | Hu | 6.7 | sway | 441.7 | 1134 | +156.8% | 915 | 2.07 |
| C2-Free | Hu | 3.11 | sway | 122.4 | 174 | +41.9% | 107 | 0.87 |
| C3-Free | Hu | 6.7 | sway | 380.1 | 738 | +94.2% | 459 | 1.21 |
| C4-Free | Hu | 3.11 | sway | 89.6 | 110 | +22.4% | 46 | 0.52 |
| C1-Fixed | Hu | 6.7 | held | 914.0 | 1743 | +90.7% | 915 | 1.00 |
| C2-Fixed | Hu | 3.11 | held | 140.6 | 283 | +101.0% | 107 | 0.76 |
| C3-Fixed | Hu | 6.7 | held | 678.2 | 1248 | +84.1% | 459 | 0.68 |
| C4-Fixed | Hu | 3.11 | held | 145.5 | 154 | +6.2% | 46 | 0.32 |

- Sway: the brace end can move out of plane relative to the frame, as in the SER 194 tests without restraint and Hu's Free tests. Held: it cannot, as in the tests with restraint (R) and Hu's Fixed tests.
- Hand is the S16 / Thornton resistance with effective length factor K = 0.65 ([hand method](hand-method.md)).
- (a) The load was still rising when the run ended, after the protocol's one longer rerun, so 2100 kN is a lower bound. GP1's load fell only 0.3% after its peak, so it too has no clear limit point.
- Data: [`coarse-mesh-both-axes.jsonl`](../data/specimens/coarse-mesh-both-axes.jsonl) for the first five tests and [`validation-v2.jsonl`](../data/specimens/validation-v2.jsonl) for the rest.

## By regime

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/error-by-regime-dark.png">
  <img alt="FE error per test grouped by brace end, angle, thickness, series and specimen history. GP tests cluster near zero; Hu tests spread from +6% to +157%." src="media/error-by-regime.png" width="640">
</picture>

| Group | Tests | FE / test | COV | FE mean abs error | FE within 10% / 15% | Hand / test | Hand mean abs error |
|---|---|---|---|---|---|---|---|
| Sway | 13 | 1.30 | 0.35 | 32.1% | 4 / 7 | 0.81 | 38.2% |
| Held out of plane | 9 | 1.41 | 0.29 | 40.8% | 3 / 4 | 0.63 | 36.9% |
| 45 deg brace | 19 | 1.37 | 0.34 | 38.1% | 7 / 10 | 0.75 | 38.5% |
| 30 deg brace (AP) | 3 | 1.21 | 0.07 | 20.7% | 0 / 1 | 0.68 | 32.2% |
| Thick, 9.8 and 13.3 mm | 10 | 1.15 | 0.12 | 15.0% | 5 / 6 | 0.65 | 35.0% |
| Thin, 6.7 mm or less | 12 | 1.51 | 0.35 | 52.9% | 2 / 5 | 0.81 | 39.9% |
| GP | 6 | 1.06 | 0.05 | 5.9% | 5 / 6 | 0.59 | 40.9% |
| SP | 4 | 1.20 | 0.15 | 19.9% | 1 / 2 | 0.68 | 31.8% |
| AP | 3 | 1.21 | 0.07 | 20.7% | 0 / 1 | 0.68 | 32.2% |
| MP3B | 1 | 0.89 | | 10.6% | 0 / 1 | 0.54 | 45.5% |
| Hu | 8 | 1.75 | 0.28 | 74.7% | 1 / 1 | 0.93 | 39.2% |
| First test on the plate | 16 | 1.26 | 0.34 | 27.5% | 6 / 10 | 0.77 | 39.1% |
| Second test on the plate | 6 | 1.58 | 0.25 | 57.7% | 1 / 1 | 0.66 | 33.8% |

A second test is one run on a plate already buckled once and straightened: SP1R, SP2R and Hu's four Fixed tests. The thin and second-test groups are mostly Hu's tests, so they repeat the Hu result. Within SER 194 alone the hand method's mean absolute error is 36.8%, and it predicts less than the test for all 14.

## Where the model fails

| Where | FE vs test | Most likely reason | Evidence |
|---|---|---|---|
| Hu's 8 tests | +6% to +157% | The brace end and splice were much less stiff than the model's rigid footprint with fixed rotation | Hu traces the gap in his own FE to rotation, slip and yielding at the splice plates (thesis pp. 91-93). His elastic FE, also with fixed rotation, overpredicts C1-Free 2.1 times; this model's Pcr sits up to 86% above his. |
| SP1R, SP2R | +45%, +19% | Second tests on straightened plates, with a brace end that was not fully held | SER 194 pp. 89 to 91 |
| AP1 to AP3, 30 deg | +12% to +28% | Not identified | Yam and Cheng's FE, with the frame modelled, also overpredicts AP1 and AP2, by 31% and 21% |
| MP3B | -11% | Test scatter between the two test frames | The same plate as GP3 (FE -1%) carried 11% more in the other frame |

The test rig did not cut Hu's Free tests short. In the protocol runs the brace end has swayed 6 to 21 mm at the FE peak of each Free test, and Hu's rig allowed 50 mm of roller travel ([`sway-at-peak.jsonl`](../data/specimens/sway-at-peak.jsonl)).

| Sensitivity, not a protocol result | Tests | FE / test | Mean absolute error | Within 10% |
|---|---|---|---|---|
| Protocol, SER 194 | 14 | 1.12 | 13.4% | 6 |
| Brace end free to rotate out of plane, SER 194 | 14 | 1.01 | 9.9% | 7 |
| Protocol, Hu | 8 | 1.75 | 74.7% | 1 |
| Brace end free to rotate out of plane, Hu | 8 | 1.44 | 46.1% | 0 |
| Imperfection Lavg / 25 instead of Lavg / 100 (Lavg: average Thornton length), Hu | 8 | 1.59 | 60.8% | 1 |

Freeing the brace-end rotation lowers every result, and the real brace end lies somewhere between fixed and free. Even full freedom leaves Hu's tests 44% high on average, with only the two C4 tests within 15%. A four times larger imperfection leaves them 59% high. Data: [`sensitivity-pinned-brace.jsonl`](../data/specimens/sensitivity-pinned-brace.jsonl), [`sensitivity-imperfection-lavg25.jsonl`](../data/specimens/sensitivity-imperfection-lavg25.jsonl), [`hu-table5.1.csv`](../data/specimens/hu-table5.1.csv).

## Brace axis

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/axis-sensitivity-dark.png">
  <img alt="FE error for the 14 SER 194 tests with the brace axis through the chamfer midpoint and through the plate corner." src="media/axis-sensitivity.png" width="600">
</picture>

| SER 194, 14 tests | FE / test | COV | Mean abs error | Within 10% / 15% |
|---|---|---|---|---|
| Chamfer-midpoint axis (used) | 1.12 | 0.12 | 13.4% | 6 / 10 |
| Corner axis (version 1) | 1.07 | 0.16 | 13.9% | 7 / 9 |

The first, five-test version of this validation put the axis through the plate corner. Version 2 puts it through the chamfer midpoint, for the reasons in the [protocol](validation-protocol.md). The two axes score almost the same on SER 194 overall, but single tests move by up to 16 points, and GP3 goes from -12.6% (corner) to -1.1%.

## Against published FE

| SER 194 test | GP1 | GP2 | GP3 | SP1 | SP2 | AP1 | AP2 | AP3 | MP3B |
|---|---|---|---|---|---|---|---|---|---|
| Yam and Cheng's FE vs test | +19.4% | +9.4% | -8.4% | +20.8% | -6.9% | +31.4% | +20.7% | -5.2% | -10.5% |
| This model vs test | +4.2% | +8.9% | -1.1% | +11.7% | +3.9% | +22.5% | +28.1% | +11.6% | -10.6% |

Yam and Cheng's own FE (SER 207 Table 2.1, plastic bifurcation with strain hardening, frame modelled for AP and MP) scores 14.7% mean absolute error on these nine tests; this model scores 11.4%. Both overpredict AP1 and AP2 by 20% or more. Data: [`ser207-table2.1.csv`](../data/specimens/ser207-table2.1.csv).

## The curves

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/specimen-curves-dark.png">
  <img alt="FE load-shortening curves for GP1, GP2, GP3, SP1 and SP2, with the test peak load as a horizontal line" src="media/specimen-curves.png">
</picture>

Only the peak load compares with the test. The tests recorded the out-of-plane movement of the frame, and the FE curve plots shortening along the brace.

## GP1 sensitivity (version 1, corner axis)

| Change | Pu (kN) | vs test |
|---|---|---|
| Coarse mesh, 16 mm (reference) | 1888 | -3.5% |
| Planned mesh, 10 mm (a) | 1878 | -4.0% |
| Finer mesh, 7 mm (a) | 1872 | -4.3% |
| Imperfection Lavg / 50 (a) | 1786 | -8.7% |
| Imperfection Lavg / 200 (a, b) | 1924 | -1.6% |
| Imperfection Lavg / 1000 (a, b) | 1941 | -0.8% |

These runs used the corner axis, so the reference is 1888 kN rather than the 2037 kN above. (a) An earlier mesh that did not trim the splice at the plate edge. (b) The run ended before the load peaked; Lavg was 185 mm.

## What is not known

- The steel model has no strain hardening.
- None of the reports gives the measured out-of-flatness, the weld size or the bolt hole size.
- SER 194 does not draw the brace axis.
- The SER 194 tests with restraint, and Hu's Fixed tests, did not fully hold the brace end; the model does.
