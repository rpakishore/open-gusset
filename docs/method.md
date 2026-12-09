# How the model works

```mermaid
flowchart LR
    A["Parameters<br/>t, W, L1, angle, edges"] --> B["Gmsh mesh<br/>S8R quad shells"]
    B --> C["Elastic buckling<br/>CalculiX *BUCKLE"]
    C -->|"Pcr"| G["Results JSONL"]
    C -->|"mode 1, scaled to Lavg/100"| D["Nonlinear run<br/>NLGEOM + plasticity"]
    D -->|"load-shortening curve, Pu"| G
    G --> H["Surrogate<br/>MLP on Pcr"]
    G --> I["Hand method<br/>Whitmore, Thornton, S16"]
```

| Symbol | Meaning |
|---|---|
| Pcr | Elastic buckling load, kN: the first eigenvalue of the buckling run |
| Pu | Capacity, kN: the peak load of the nonlinear run |
| W | Whitmore width, mm: the bolt gauge plus a 30 deg spread each side over the bolt group |
| L1, L2, L3 | Thornton lengths, mm: from the centre and the two ends of the Whitmore section, along the brace, to the plate edge |
| Lavg | (L1 + L2 + L3) / 3 |

Code: [`src/open_gusset/model.py`](../src/open_gusset/model.py). Units are N, mm and MPa.

## The plate

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/gusset-anatomy-dark.svg">
  <img alt="GP1 plate with brace axis, bolt group, rigid footprint, Whitmore section and Thornton lengths L1, L2, L3" src="media/gusset-anatomy.svg" width="640">
</picture>

| Feature | How the model treats it |
|---|---|
| Frame edges | The column face (x = 0) and beam face (y = 0). Clamped or pinned. |
| Free edges | The rest of the outline, with no stiffeners. |
| Brace axis | A line through the work point at angle theta from the beam. The brace load acts along it. For the test specimens it runs through the chamfer midpoint; for the synthetic plates, through the plate corner. |
| Rigid footprint | The area under the splice: the bolt group plus its edge distances. It moves as one piece. |
| Brace end | The footprint moves along the axis and is held across it in plane. Out of plane it cannot rotate, and it is either free to translate (sway) or held (nonsway). |

Sway copies the Alberta tests "without restraint" (SER 194, pp. 24-25), where the frame moved out of plane while tension rods held the brace in line. Nonsway copies the tests "with restraint". In both, the brace was assumed to give the plate full rotational restraint, and the [validation](validation.md) shows where that assumption breaks.

## The mesh

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/mesh-dark.png">
  <img alt="GP1 mesh: 906 quadratic shell elements, footprint shaded blue, frame edge nodes in orange" src="media/mesh.png" width="560">
</picture>

- Elements are S8R, CalculiX's 8-node quadratic shell with reduced integration.
- Gmsh builds an all-quad mesh (frontal-Delaunay, then recombination).
- The footprint outline is part of the geometry, so element edges follow it.
- Where the splice runs past the plate edge, only the plate is meshed.
- The same inputs always give the same mesh.

| Mesh | Element size | Used for |
|---|---|---|
| Planned | min(W, L1) / 20, kept in 8 to 15 mm. Test plates: 10 mm (GP), 12.5 mm (SP). | Elastic runs and a first nonlinear batch |
| Coarse | Planned x 1.6 | Final nonlinear runs and the test results |

On an Intel i7-12700, one model per core, the coarse mesh runs 2.3 to 2.8 times faster (6 plates timed: 1.3 to 3.4 CPU minutes each). It changes Pu by +0.86% on average and +3.5% at most. That comparison covers 49 of the 50 plates, because one plate failed at the planned mesh ([CalculiX notes](calculix-notes.md)).

## Two analyses

| | Elastic buckling | Nonlinear |
|---|---|---|
| CalculiX step | `*BUCKLE`, 3 modes | `*STATIC` with `NLGEOM` (large displacements) |
| Steel | Elastic, nu = 0.3 | Elastic-perfectly plastic at Fy |
| Through the thickness | One shell section | 4 layers, so yield can spread through the thickness |
| Footprint | `*RIGID BODY` | `*EQUATION` ties to one master node |
| Load | 1 kN along the axis, toward the frame | Shortening imposed on the master node |
| Result | Pcr | Load-shortening curve and Pu |

The nonlinear run uses ties because `*RIGID BODY` makes CalculiX converge very slowly with `NLGEOM`.

## Imperfection and loading

The nonlinear run starts from buckling mode 1, scaled so its largest out-of-plane offset is Lavg / 100. That amplitude was fixed before any comparison with a test, from published FE of the same tests ([sources](sources.md)), and never tuned.

The brace shortens by 4 Fy Lavg / E, and at least 1 mm. Every run peaks or flattens out before that.

## What counts as capacity

| End state | Rule | Synthetic plates |
|---|---|---|
| Peak | The load falls at least 1% below its maximum by the end of the run | 35 of 50 |
| Yield plateau | The load changes less than 1% over the last quarter of the shortening | 15 of 50 |

For a plateau, Pu is the plateau load. Strain hardening would raise it, so treat it as a lower bound.

## Synthetic plates

There are two generated sets: 200 plates for elastic runs and 50 for nonlinear runs. A Latin hypercube with fixed seeds draws them ([`sample.py`](../src/open_gusset/sample.py)).

| Input | Range |
|---|---|
| Thickness t | 6 to 25 mm |
| Whitmore width W | 150 to 500 mm |
| Thornton L1 | 100 to 450 mm drawn; 156 to 449 mm after the check below |
| Brace angle | 30 to 60 deg |
| Frame edges | Clamped or pinned, alternating |
| Fy | 350 MPa |

- Every plate is a corner gusset with the brace axis through the plate corner.
- The connection length (first to last bolt row) is 0.55 W and the bolt gauge 0.365 W. With the 30 deg spread, that makes the Whitmore width exactly W.
- A plate is dropped if its footprint comes within 20 mm of the frame.

## Run it

```bash
uv run python -m open_gusset.specimens GP1 --coarse                           # one test specimen
uv run python -m open_gusset.sample cases/                                    # the 250 synthetic plates
uv run python -m open_gusset.batch cases/nonlinear.jsonl out.jsonl --coarse   # one ccx job per core
```
