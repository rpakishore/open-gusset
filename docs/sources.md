# Sources

| Tests | Measured peak loads (kN) | Where they come from |
|---|---|---|
| GP1, GP2, GP3 (sway) | 1956, 1356, 742 | SER 194 Table 3.1 (p. 61), Table 8.1 (p. 213) |
| SP1, SP2 (sway) | 1606, 1010 | SER 194 Table 4.1 (p. 92), Table 8.1 |
| GP1R, GP2R, GP3R (held out of plane) | 2057, 1487, 790 | SER 194 Table 3.1, Table 8.1 |
| SP1R, SP2R (held out of plane) | 1760, 1477 | SER 194 Table 4.1, "Ultimate Load With Restraint" |
| AP1, AP2, AP3 (30 deg, sway) | 1720, 1210, 728 | SER 194 Table 5.1 (p. 117), Table 8.1 |
| MP3B (sway, zero moment) | 821 | SER 194 Table 8.1; SER 207 Table 1.1 (p. 3) |
| Hu C1, C2, C3, C4 Free (sway) | 441.7, 122.4, 380.1, 89.6 | Hu Table 5.1 (p. 100) |
| Hu C1, C2, C3, C4 Fixed (held out of plane) | 914.0, 140.6, 678.2, 145.5 | Hu Table 5.1 |

Every value above was read off the scanned page, not only from OCR text. Page numbers are the printed ones.

## Material

| Plate | Fy (MPa) | E (MPa) | Used for | Source |
|---|---|---|---|---|
| 13.3 mm | 295 | 207 600 | GP1, SP1, AP1 and their R tests | SER 194 Table 3.2 (p. 61) |
| 9.8 mm | 305 | 210 200 | GP2, SP2, AP2 and their R tests | SER 194 Table 3.2 |
| 6.5 mm | 275 | 196 000 | GP3, GP3R, AP3, MP3B | SER 194 Table 3.2 |
| 6.70 mm | 505 | 211 000 | Hu C1, C3 | Hu Table 4.1 (p. 55) |
| 3.11 mm | 240 | 197 000 | Hu C2, C4 | Hu Table 4.1 |

SER 194 values are averages of four coupons. Hu's are averages of two. SER 194 has one table for all its specimens, so MP3B and the AP plates use the same values as GP.

## Geometry

| Item | Value | Source |
|---|---|---|
| GP, MP outline | 500 x 400, 125 x 125 chamfer | SER 194 Fig. 2.3 (p. 37) |
| SP outline | 850 x 700, 125 x 125 chamfer | SER 194 Fig. 2.3 |
| AP outline | 500 x 400, right edge 183.5, top edge 375, chamfer at 60 deg to the top edge | SER 194 Fig. 2.3 |
| SER 194 bolts | M22 A325, 2 lines 68 mm apart, rows 70 mm apart, first row 50 mm from the chamfer; 8 bolts (GP, AP, MP) or 12 (SP) | SER 194 p. 23, Fig. 2.3 |
| SER 194 splice | 148 mm wide, 870 mm long, 50 mm end distance | SER 194 Fig. 2.4, Table 2.2 |
| Hu outlines | 850 x 550 (C1, C2) and 850 x 700 (C3, C4), 130 x 130 chamfer | Hu Table 3.1 (p. 28), Fig. 3.1 (p. 29) |
| Hu bolts | 3/4 in. A325, 2 lines 135 mm apart, 6 rows 75 mm apart, first row 36 mm from the chamfer | Hu p. 22, Figs. 3.1, 3.2 |
| Hu splice | 185 mm wide, 897 mm long, 36 mm end distance | Hu Fig. 3.2 (p. 30) |
| Hu brace axis | Drawn through the middle of the bolt group and of the chamfer | Hu Fig. 3.1 |

## Primary sources

| Short name | Reference | Pages |
|---|---|---|
| SER 194 | M.C.H. Yam and J.J.R. Cheng, *Experimental Investigation of the Compressive Behavior of Gusset Plate Connections*, Structural Engineering Report No. 194, University of Alberta, 1993. [PDF](https://ualberta.scholaris.ca/server/api/core/bitstreams/98f8cc37-4704-4dc4-a8f9-57d6d7a4928d/content) | PDF page = printed + 7 |
| SER 207 | M.C.H. Yam and J.J.R. Cheng, *Analytical Investigation of the Compressive Behavior and Strength of Steel Gusset Plate Connections*, Structural Engineering Report No. 207, University of Alberta, 1994. [PDF](https://ualberta.scholaris.ca/server/api/core/bitstreams/7a6ad626-c10e-411c-913c-cfdbb73d4b72/content) | PDF page = printed + 13 |
| Hu | S.Z. Hu, *Compressive Behavior of Gusset Plate Connections*, MSc thesis, University of Alberta, 1987. The tests are also summarised in Cheng and Hu (1987), SSRC Annual Technical Session, pp. 191-205. [PDF](https://ualberta.scholaris.ca/server/api/core/bitstreams/74d1ccac-a162-4dac-bc31-2c837b34b8e4/content) | PDF page = printed + 15 |

All three are scanned. This repo does not copy their text or figures, and every drawing here is redrawn from the model's own geometry.

## Key statements

| Topic | The source says | Page |
|---|---|---|
| Steel grade | "All the specimens were fabricated using CSA G40.21-M87 300W steel." The model uses the measured Fy. | SER 194 p. 20 |
| Frame | "All the specimens were directly welded onto the beam and column." | SER 194 p. 23 |
| Brace restraint | "the bracing member provides infinite rotational restraint to the gusset plate connection" | SER 194 p. 20 |
| Without restraint | "the distributing beam was allowed to move out-of-plane while the diagonal bracing member was fixed in place by the tension rods" | SER 194 p. 25 |
| With restraint | "both the distributing beam and the diagonal bracing member were restrained from out-of-plane movement" | SER 194 p. 25 |
| Restraint not perfect | "considerable movement was recorded at the tension rod restraint location due to local bending of the web of bracing member" | SER 194 p. 60 |
| SP retests | "same specimens were used to conduct the tests of both restraint conditions"; after straightening, "appreciable imperfection still existed" | SER 194 pp. 22, 90 |
| AP frame | "scheme II test setup was employed to perform the tests. A 30° brace angle was chosen" | SER 194 p. 112 |
| MP3B | "specimen MP3B was tested without beam and column moment" | SER 194 p. 136 |
| EP failure | "failure of these specimens occurred in the splice member at the conjunction of gusset-to-splice" | SER 194 p. 202 |
| AP and MP frame in FE | "the beam and column supporting the gusset plate specimens were also included in the model" | SER 207 p. 12 |
| Hu edges | "The gusset plate itself was directly welded to the edge plates ... and it was then bolted to the test frame" | Hu p. 23 |
| Hu Free and Fixed | "The free case allowed the bottom of the test frame to move laterally and fixed case did not allow such movement, but for both cases the rotation at the bottom of the test frame was prohibited." | Hu p. 25 |
| Hu roller limit | "The maximum allowable lateral displacement of the roller underneath the test frame was 50 mm." | Hu p. 26 |

## Published hand-method loads

| Tests | Whitmore (kN) | Thornton, K = 0.65 (kN) | Source |
|---|---|---|---|
| GP1, GP2, GP3 and their R tests | 1216, 930, 555 | 1142, 828, 459 | SER 194 Table 3.1 |
| SP1, SP2 and their R tests | 1852, 1416 | 1228, 640 | SER 194 Table 4.1 |
| AP1, AP2, AP3 | 1216, 930, 555 | 1147, 833, 469 | SER 194 Table 5.1 |
| Hu, 6.70 mm and 3.11 mm plates | 1922, 424 | not given | Hu Table 5.1 |

SER 194 Table 8.1 lists test / Whitmore ratios of 1.56 and 1.55 for AP1 and AP2, which do not match Table 5.1 (1720 / 1216 = 1.41). The tests use Table 5.1.

## What the reports do not give

| Item | How the model handles it |
|---|---|
| Brace axis in SER 194 | Through the chamfer midpoint, as in Hu Fig. 3.1 and SER 207 Fig. 2.2. See [protocol](validation-protocol.md). |
| Measured out-of-flatness | Mode 1 at Lavg / 100, fixed in advance |
| Weld size | Frame edges taken as clamped |
| Bolt hole size | Not modelled: the footprint is rigid |
| Strain hardening | Not modelled: elastic-perfectly plastic |

## Cross-checks

| Source | Used for |
|---|---|
| Dowswell, *AISC Engineering Journal*, 2006, second quarter. [PDF](https://ej.aisc.org/index.php/engj/article/download/877/876) | Whitmore widths 12.22 in. (310 mm, GP) and 18.59 in. (472 mm, SP); Hu's plates 22.36 in. (568 mm) and Thornton length 14.50 in. (368 mm) for C3 and C4 |
| SER 207 Table 2.1 (p. 32) | Yam and Cheng's own FE (plastic bifurcation, no imperfection): test / FE from 0.76 to 1.12 on GP, SP, AP and MP |
| 12th Canadian Conference on Earthquake Engineering, 2019, paper 192-1CRc-159. [PDF](https://www.caee.ca/12CCEEpdf/192-1CRc-159.pdf) | Abaqus FE of GP and SP: 0.7 to 6.6% error, with the imperfection chosen for each specimen |
| Walbridge, Grondin and Cheng, University of Alberta SER 225, 1998, as summarised by Dowswell 2006 | FE with a 2 mm imperfection, about Lavg / 80 to Lavg / 92 on the GP plates, and full restraint at the splice |
| *Civil Engineering Journal* (CTU Prague), 2017. [PDF](https://ojs.cvut.cz/ojs/index.php/cej/article/download/8971/6788) | Repeats SER 194 Table 3.2, a check on the reading of that table |
