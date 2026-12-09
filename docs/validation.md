# Validation: the Alberta tests

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/validation-dark.png">
  <img alt="Predicted vs measured capacity for GP1, GP2, GP3, SP1, SP2. FE points sit near the diagonal; hand-method points sit well below." src="media/validation.png" width="600">
</picture>

Yam and Cheng loaded gusset plates to failure at the University of Alberta and published the results as Structural Engineering Report 194 (SER 194) in 1993. The model reproduces five of those tests with no tuning. GP stands for "general" plates and SP for "size" plates (SER 194 Table 2.1).

## Results

| Specimen | Plate (mm, width x height) | t (mm) | Test peak load (kN) | FE Pu (kN) | FE vs test |
|---|---|---|---|---|---|
| **GP1** | 500 x 400 | 13.3 | 1956 | 1888 | **-3.5%** |
| GP2 | 500 x 400 | 9.8 | 1356 | 1344 | -0.9% |
| GP3 | 500 x 400 | 6.5 | 742 | 649 | -12.6% |
| SP1 | 850 x 700 | 13.3 | 1606 | 1690 | +5.3% |
| SP2 | 850 x 700 | 9.8 | 1010 | 994 | -1.6% |

- Mean absolute error 4.8%, with 4 of 5 within 10%. FE / test averages 0.97, so the model reads slightly low overall.
- GP1 was picked as the main comparison before any run, because it is a compact plate that yielded extensively before it buckled (SER 194 p. 58).
- A 2019 Abaqus study of the same tests reports 0.7 to 6.6% error, with the imperfection tuned for each specimen ([sources](sources.md)). Here the imperfection was fixed in advance.

All runs use the coarse mesh (16 mm GP, 20 mm SP) and a brace axis through the plate corner. Data: [`data/specimens/coarse-mesh-both-axes.jsonl`](../data/specimens/coarse-mesh-both-axes.jsonl).

## The curves

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/specimen-curves-dark.png">
  <img alt="FE load-shortening curves for the five specimens, with the test peak load as a horizontal line" src="media/specimen-curves.png">
</picture>

Only the peak load compares with the test. The tests recorded the out-of-plane movement of the frame, and the FE curve plots shortening along the brace, so the two x axes measure different things.

## How the specimens are modelled

| Item | Value | Source |
|---|---|---|
| Outline | 500 x 400 (GP) or 850 x 700 (SP), 125 x 125 chamfer at the free corner | SER 194 Fig. 2.3 |
| Bolts | M22, 2 lines at 68 mm gauge, 70 mm pitch; 4 rows (GP), 6 rows (SP) | Fig. 2.3 |
| Splice | 148 mm wide, first bolt row 50 mm from the chamfer | Figs. 2.3, 2.4 |
| Steel | Measured Fy and E for each thickness | Table 3.2 |
| Frame edges | Clamped: the plate was welded to the beam and column | p. 23 |
| Brace end | Free to move out of plane, no rotation | pp. 20, 24-25 |

Code: [`src/open_gusset/specimens.py`](../src/open_gusset/specimens.py). Quotes and page numbers: [sources](sources.md).

## Where the brace axis runs

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/axis-sensitivity-dark.png">
  <img alt="FE error per specimen for two brace-axis positions. GP1 stays within 10 percent either way." src="media/axis-sensitivity.png" width="640">
</picture>

SER 194 does not state where the brace axis runs. The model puts it through the plate corner, where the beam and column faces meet. That axis reproduces the published Whitmore widths, and its hand-method loads come closer to the published Thornton loads than an axis through the middle of the chamfer.

| | Corner axis (used) | Chamfer-midpoint axis |
|---|---|---|
| Mean absolute error | 4.8% | 6.0% |
| Within 10% | 4 of 5 | 4 of 5 |
| Largest miss | GP3 -12.6% | SP1 +11.7% |

GP1 is within 10% with either axis.

## GP1 sensitivity

Lavg is the average Thornton length, 185 mm for GP1 ([method](method.md)).

| Change | Pu (kN) | vs test |
|---|---|---|
| Coarse mesh, 16 mm (reference) | 1888 | -3.5% |
| Planned mesh, 10 mm (a) | 1878 | -4.0% |
| Finer mesh, 7 mm (a) | 1872 | -4.3% |
| Imperfection Lavg / 50 (a) | 1786 | -8.7% |
| Imperfection Lavg / 200 (a, b) | 1924 | -1.6% |
| Imperfection Lavg / 1000 (a, b) | 1941 | -0.8% |

(a) Run with an earlier version of the mesh that did not trim the splice at the plate edge. The current code meshes these plates with slightly fewer nodes.
(b) The run ended before the load peaked, so this is not a true limit load.

A larger imperfection lowers the capacity. GP1 stays within 10% for every amplitude from Lavg / 50 down.

## What is not known

- GP3 misses by 12.6%. It is the thinnest plate (6.5 mm) and the most sensitive to imperfection, and a smaller out-of-flatness than Lavg / 100 would raise its FE load. SER 194 does not report the measured out-of-flatness.
- The steel model has no strain hardening.
- SER 194 does not give the weld size, the bolt hole size, or which splice type each specimen used.
