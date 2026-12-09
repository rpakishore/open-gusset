# CalculiX notes

| Problem | What happened | What the model does |
|---|---|---|
| `*RIGID BODY` with `NLGEOM` (large displacements) | Equilibrium iterations converge at a linear rate even while the plate is elastic, so runs crawl | The nonlinear runs tie the footprint to one master node with linear `*EQUATION`s |
| Rotation boundary conditions on shells | CalculiX turns shells into solid elements internally; a fixed rotation adds a "knot" (an internal rigid connection). Runs still converge, slowly | Accepted on clamped frame edges. The nonlinear footprint uses translations only |
| `*RIGID BODY` keywords | The parameters are `REF NODE=` and `ROT NODE=` | Both are written for the elastic run |
| Buckle `.dat` layout | The static state before buckling prints before mode 1 | `parse_buckle` in `model.py` reads the second displacement block |
| Thick plate, fine mesh | Plate n030 (t = 24.9 mm, 9 mm mesh) stopped at the first increment with "nonpositive jacobian determinant" | It ran normally at the coarse mesh; that result is in `data/runs/nonlinear.jsonl` |

Tested with CalculiX 2.21 and Gmsh 4.15.

## Footprint: rigid body vs ties

| | Elastic run | Nonlinear run |
|---|---|---|
| Keyword | `*RIGID BODY`, with `*TRANSFORM` turning the reference node's axes to the brace axis | `*EQUATION`, one per node and direction |
| Fixed | Translations and rotations | Translations |
| Load | 1 kN on the reference node, along the brace axis | Displacement of the master node |

The ties leave shell rotations inside the footprint free. The footprint still stays flat, because every node in it shares one out-of-plane displacement.

## Running ccx

- `run_ccx` in `model.py` sets `OMP_NUM_THREADS`, `CCX_NPROC_EQUATION_SOLVER` and `CCX_NPROC_STIFFNESS` to 1. The batch runner then runs one model per core.
- A run counts as done when ccx exits with code 0 and prints "Job finished".
- Set the `CCX` environment variable to use a ccx that is not on `PATH`.

## Install without root

`apt-get download` needs no root. Unpack the two packages into a folder and add a wrapper that points ccx at the bundled library:

```bash
mkdir -p ~/.local/opt/calculix && cd ~/.local/opt/calculix
apt-get download calculix-ccx libspooles2.2t64
for d in *.deb; do dpkg-deb -x "$d" root; done
printf '#!/bin/sh\nR=%s/root\nLD_LIBRARY_PATH="$R/usr/lib/x86_64-linux-gnu" exec "$R/usr/bin/ccx" "$@"\n' "$PWD" > ccx
chmod +x ccx
export CCX="$PWD/ccx"
```

ccx also needs `libarpack2t64`, BLAS, LAPACK and `libgfortran5`. Run `ldd root/usr/bin/ccx` and download any library it reports as "not found" the same way.

Gmsh's Python wheel needs the system libraries `libglu1-mesa`, `libxcursor1`, `libxft2` and `libxinerama1` on Linux without a desktop. Without them, `import gmsh` fails with an OSError such as "libGLU.so.1: cannot open shared object file". With root, install them with apt. Without root, download them into the same folder and put their library folder on `LD_LIBRARY_PATH` before you run Python:

```bash
cd ~/.local/opt/calculix
apt-get download libglu1-mesa libxcursor1 libxft2 libxinerama1
for d in libglu1*.deb libxcursor1*.deb libxft2*.deb libxinerama1*.deb; do dpkg-deb -x "$d" root; done
export LD_LIBRARY_PATH="$PWD/root/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

The export lasts for the current shell only; add it to your shell profile with the full path to keep it. `apt-get download` does not fetch dependencies, so if `import gmsh` still fails, the error names the next missing library (for example `libOpenGL.so.0` from `libopengl0`). Download its package the same way and repeat until the import works. The paths above are for x86_64.
