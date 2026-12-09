"""Hand method for gusset plates in compression: Whitmore 30 deg spread, Thornton strip,
CSA S16 column curve. Pure geometry and arithmetic, no FE.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from .model import Gusset


def _ray_hit(poly: list[tuple[float, float]], p: np.ndarray, d: np.ndarray) -> tuple[float, int]:
    """Distance from p along d to the first polygon edge it crosses (p inside), and that edge index."""
    best = (math.inf, -1)
    n = len(poly)
    for i in range(n):
        a = np.asarray(poly[i])
        b = np.asarray(poly[(i + 1) % n])
        e = b - a
        m = np.array([[d[0], -e[0]], [d[1], -e[1]]])
        det = np.linalg.det(m)
        if abs(det) < 1e-12:
            continue
        tt, ss = np.linalg.solve(m, a - p)
        if tt > 1e-9 and -1e-9 <= ss <= 1 + 1e-9 and tt < best[0]:
            best = (float(tt), i)
    return best


def hand_method(gp: Gusset, k: float = 0.65, n: float = 1.34, phi: float = 1.0) -> dict:
    """Whitmore (30 deg) + Thornton strip, CSA S16 column curve.

    Whitmore width is clipped to the plate. L1 is the centre length, L2 and L3 the two ends,
    each measured from the Whitmore section along the brace axis to the first plate edge
    (a free edge counts as the end, as in common practice). Lavg = (L1+L2+L3)/3.
    """
    u = gp.u
    c = gp.at(gp.s_w, 0.0)
    half = gp.whitmore / 2
    ends = []
    for sgn in (1, -1):
        dist, _ = _ray_hit(gp.poly, c, sgn * gp.v)
        ends.append(min(half, dist))
    w_eff = ends[0] + ends[1]
    ls = []
    for nn in (0.0, ends[0] - 1e-6, -(ends[1] - 1e-6)):
        dist, _ = _ray_hit(gp.poly, gp.at(gp.s_w, nn), -u)
        ls.append(dist)
    l1, l2, l3 = ls
    lavg = (l1 + l2 + l3) / 3
    area = w_eff * gp.t
    r = gp.t / math.sqrt(12)
    klr = k * lavg / r
    fe = math.pi**2 * gp.e / klr**2
    lam = math.sqrt(gp.fy / fe)
    cr = phi * area * gp.fy * (1 + lam ** (2 * n)) ** (-1 / n)
    # The same strip with L1 only (the usual simplification) for reference.
    klr1 = k * l1 / r
    cr_l1 = phi * area * gp.fy * (1 + (gp.fy / (math.pi**2 * gp.e / klr1**2)) ** n) ** (-1 / n)
    return {
        "whitmore": w_eff,
        "L1": l1,
        "L2": l2,
        "L3": l3,
        "Lavg": lavg,
        "klr": klr,
        "Pe_kN": fe * area / 1000,
        "Cr_kN": cr / 1000,
        "Cr_L1_kN": cr_l1 / 1000,
        "Py_kN": area * gp.fy / 1000,
    }
