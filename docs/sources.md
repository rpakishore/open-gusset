# Sources

| Number used in the model | Value | Where it comes from |
|---|---|---|
| Peak loads, tests without out-of-plane restraint | GP1 1956, GP2 1356, GP3 742, SP1 1606, SP2 1010 kN | SER 194 Table 8.1 (p. 213), Tables 3.1, 4.1 |
| Plate outlines | 500 x 400 (GP), 850 x 700 (SP), 125 x 125 chamfer | SER 194 Fig. 2.3 (p. 37) |
| Thickness | 13.3, 9.8, 6.5 mm | SER 194 Table 2.1 |
| Fy / E, 13.3 mm plate | 295 / 207 600 MPa | SER 194 Table 3.2 (p. 61) |
| Fy / E, 9.8 mm plate | 305 / 210 200 MPa | SER 194 Table 3.2 |
| Fy / E, 6.5 mm plate | 275 / 196 000 MPa | SER 194 Table 3.2 |
| Bolts | M22 A325, 2 lines, 68 mm gauge, 70 mm pitch; 8 bolts in total (GP) or 12 (SP) | SER 194 p. 23, Fig. 2.3 |
| Splice width | 148 mm | SER 194 Fig. 2.4, Table 2.2 |
| Published Whitmore loads | 1216, 930, 555, 1852, 1416 kN | SER 194 Tables 3.1, 4.1 |
| Published Thornton loads (K = 0.65) | 1142, 828, 459, 1228, 640 kN | SER 194 Tables 3.1, 4.1 |

## Primary source

M.C.H. Yam and J.J.R. Cheng, *Experimental Investigation of the Compressive Behavior of Gusset Plate Connections*, Structural Engineering Report No. 194, University of Alberta, September 1993.
[PDF at the University of Alberta repository](https://ualberta.scholaris.ca/server/api/core/bitstreams/98f8cc37-4704-4dc4-a8f9-57d6d7a4928d/content) (scanned, 238 pages). Page numbers in these docs are the printed ones; the PDF page is the printed page + 7.

This repo does not copy the report, its text or its figures. Every drawing here is redrawn from the model's own geometry.

## Key statements

| Topic | SER 194 says | Page |
|---|---|---|
| Steel grade | "All the specimens were fabricated using CSA G40.21-M87 300W steel." The model uses the measured Fy from Table 3.2, not the nominal 300 MPa. | 20 |
| Frame | "All the specimens were directly welded onto the beam and column." | 23 |
| Brace restraint | "the bracing member provides infinite rotational restraint to the gusset plate connection" | 20 |
| Sway test | "the distributing beam was allowed to move out-of-plane while the diagonal bracing member was fixed in place by the tension rods" | 25 |
| GP failure | "All the specimens were failed in sway buckling" | 55 |
| SP failure | "sway buckling of the connection" | 86 |

## What the report does not give

| Item | How the model handles it |
|---|---|
| Brace axis position | Inferred: through the plate corner. Sensitivity run through the chamfer midpoint. See [validation](validation.md). |
| Measured out-of-flatness | Mode 1 at Lavg / 100, fixed in advance |
| Weld size | Frame edges taken as clamped |
| Bolt hole size | Not modelled: the footprint is rigid |
| Splice type per specimen (WT or plate) | Not needed: the footprint is rigid either way |
| Strain hardening | Not modelled: elastic-perfectly plastic |

## Cross-checks

| Source | Used for |
|---|---|
| Dowswell, *AISC Engineering Journal*, 2006, second quarter. [PDF](https://ej.aisc.org/index.php/engj/article/download/877/876) | Whitmore widths 12.22 in. (310 mm, GP) and 18.59 in. (472 mm, SP); the model gets 310.5 and 472.2 mm |
| 12th Canadian Conference on Earthquake Engineering, 2019, paper 192-1CRc-159. [PDF](https://www.caee.ca/12CCEEpdf/192-1CRc-159.pdf) | Abaqus FE of the same tests: 0.7 to 6.6% error, with an imperfection of the Thornton length / 67 to / 200 chosen per specimen |
| Walbridge, Grondin and Cheng, University of Alberta SER 225, 1998, as summarised by Dowswell 2006 (not read directly) | FE with a 2 mm imperfection, about Lavg / 92 for the GP plates, and full restraint at the splice |
| *Journal of Structural Engineering* paper, 2010, hosted by R. Ballarini (University of Houston). [PDF](https://ballarini.cive.uh.edu/wp-content/uploads/2014/10/journal-of-structural-engineering.pdf) | Independent description of SP1: a 725 mm long free top edge, 13.3 mm thick, which matches the SER 194 outline |
| *Civil Engineering Journal* (CTU Prague), 2017. [PDF](https://ojs.cvut.cz/ojs/index.php/cej/article/download/8971/6788) | Repeats the SER 194 Table 3.2 material values, a check on the reading of that table |

These studies used imperfections from Lavg / 67 to Lavg / 200 (taking the Thornton length as Lavg). The model's Lavg / 100 lies inside that range.
