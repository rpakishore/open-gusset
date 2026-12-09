# Hand method vs FE

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/s16-ratio-dark.png">
  <img alt="S16 resistance over FE capacity for 50 synthetic plates against Thornton slenderness. Mean 0.63, all points below 1." src="media/s16-ratio.png" width="640">
</picture>

| Hand-method resistance Cr divided by | Mean | Spread |
|---|---|---|
| FE capacity Pu, 50 synthetic plates | 0.63 | coefficient of variation 0.16, range 0.44 to 0.92 |
| Measured peak load, 14 SER 194 tests | 0.63 | range 0.49 to 0.80 |
| Measured peak load, all 22 Alberta tests | 0.74 | range 0.32 to 2.07 |

The hand method is on the safe side for every synthetic plate and every SER 194 test, with margins from 8% to 56% on the synthetic plates. It is not on the safe side for three of Hu's 6.7 mm tests: C1-Free (ratio 2.07), C3-Free (1.21) and C1-Fixed (1.00). The FE model overpredicts those tests too ([validation](validation.md)).

## The method

This is the usual check for a gusset plate in compression: a column strip under the bolts, sized by Whitmore and Thornton, designed with the CSA S16 column curve. Code: [`src/open_gusset/hand.py`](../src/open_gusset/hand.py).

| Step | Rule |
|---|---|
| Whitmore width | Spread 30 deg each side from the outer bolts of the first row to the last row. Trim to the plate. |
| Strip area A | Whitmore width x t |
| Thornton lengths | L1 from the centre of the Whitmore section, L2 and L3 from its two ends, each along the brace axis to the first plate edge it meets |
| Effective length | K Lavg, with Lavg = (L1 + L2 + L3) / 3 and K = 0.65 |
| Radius of gyration | r = t / sqrt(12) |
| Resistance Cr | CSA S16 column curve with n = 1.34 (the curve exponent) and phi = 1 (no resistance factor) |
| Elastic load Pe | pi^2 E A / (K Lavg / r)^2 |
| Whitmore yield | Fy A |

L2 or L3 can end on a free edge or a frame edge, whichever the line meets first. With phi = 1 the comparison is with nominal strength.

## Check against SER 194

| Test | Whitmore yield (kN) | Published | Cr, chamfer-midpoint axis (kN) | Cr, corner axis (kN) | Published Thornton load |
|---|---|---|---|---|---|
| GP1 | 1218 | 1216 | 1175 (+2.9%) | 1157 (+1.3%) | 1142 |
| GP2 | 928 | 930 | 855 (+3.2%) | 826 (-0.2%) | 828 |
| GP3 | 555 | 555 | 447 (-2.5%) | 414 (-9.9%) | 459 |
| SP1 | 1852 | 1852 | 1285 (+4.6%) | 1201 (-2.2%) | 1228 |
| SP2 | 1411 | 1416 | 718 (+12.2%) | 648 (+1.3%) | 640 |
| AP1 | 1218 | 1216 | 1181 (+2.9%) | 1175 (+2.4%) | 1147 |
| AP2 | 928 | 930 | 865 (+3.8%) | 863 (+3.6%) | 833 |
| AP3 | 555 | 555 | 460 (-1.9%) | 463 (-1.2%) | 469 |

Whitmore loads match within 0.4%, and the tests with restraint share these plates and loads. Neither brace axis reproduces every published Thornton load, since the corner axis misses GP3 by 10% and the chamfer-midpoint axis misses SP2 by 12%. The model uses the chamfer-midpoint axis for the reasons in the [protocol](validation-protocol.md).

## Nonlinear capacity

On the 50 synthetic plates (coarse mesh):

- Cr / Pu averages 0.59 for plates with clamped frame edges and 0.66 for pinned.
- Pu / Whitmore yield averages 1.45, with a range of 0.71 to 2.22. 47 plates carry more than the Whitmore yield load and 3 fail below it.

## Elastic buckling

The elastic set has 200 plates: 150 to fit things on, 50 held back for testing. On the 50 test plates:

| Hand estimate of Pcr | Mean absolute error |
|---|---|
| Pe with K = 0.65 | 69.8% |
| Clamped frame edges only | 46% |
| Pinned frame edges only | 93% |
| K fitted to the 150 other plates, one per edge type (0.47 clamped, 0.82 pinned) | 43% |

Pe / Pcr averages 1.27 with a coefficient of variation of 0.68, so the hand estimate errs both high and low. Even with a fitted K, one strip length and width cannot follow the buckled shape of the whole plate. The [surrogate](surrogate.md) gets 2.89% on the same 50 plates.

Data: [`data/runs/summary.json`](../data/runs/summary.json). Reproduce every number with `uv run python scripts/tables.py`.
