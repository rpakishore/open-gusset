"""Shared data loaders and chart styling for the figure scripts.

Every chart is drawn twice, once per GitHub theme: docs/media/<name>.png (light) and
docs/media/<name>-dark.png (dark). The docs pick one with a <picture> element.
Palette: three categorical slots (blue, orange, aqua), checked for colour-vision
deficiency separation and contrast on both GitHub surfaces.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from open_gusset.hand import hand_method
from open_gusset.specimens import ORIGINAL, SPEC, build

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MEDIA = ROOT / "docs" / "media"

THEMES = {
    "light": {
        "surface": "#ffffff",
        "text": "#1f2328",
        "muted": "#59636e",
        "grid": "#e6e8eb",
        "band": "#eef1f4",
        "s1": "#257de0",
        "s2": "#f47230",
        "s3": "#00b894",
    },
    "dark": {
        "surface": "#0d1117",
        "text": "#e6edf3",
        "muted": "#9198a1",
        "grid": "#262c36",
        "band": "#1a2029",
        "s1": "#338ced",
        "s2": "#e76624",
        "s3": "#00a888",
    },
}


def rows(path: str) -> list[dict]:
    return [json.loads(x) for x in (DATA / path).read_text().splitlines() if x.strip()]


def summary() -> dict:
    return json.loads((DATA / "runs" / "summary.json").read_text())


def specimen_runs() -> dict[tuple[str, str], dict]:
    """Coarse-mesh specimen runs keyed by (name, axis).

    The file does not record the axis; each row's hand-method result (stored with the run)
    identifies it, since the Thornton lengths differ between the two axis positions.
    """
    out = {}
    for r in rows("specimens/coarse-mesh-both-axes.jsonl"):
        hits = [
            a
            for a in ("corner", "mid")
            if abs(hand_method(build(r["name"], axis=a))["Cr_kN"] - r["hand"]["Cr_kN"]) < 1e-6
        ]
        assert len(hits) == 1 and (r["name"], hits[0]) not in out, (r["name"], hits)
        out[(r["name"], hits[0])] = r
    assert len(out) == 10, "expected one run per specimen and axis"
    return out


NAMES = list(ORIGINAL)


def style(ax, c: dict) -> None:
    ax.set_facecolor(c["surface"])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(c["grid"])
    ax.tick_params(colors=c["muted"], labelsize=10, length=0, pad=6)
    ax.grid(True, color=c["grid"], linewidth=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.label.set_color(c["muted"])
    ax.yaxis.label.set_color(c["muted"])
    ax.title.set_color(c["text"])


def figure(c: dict, *args, **kw):
    fig, ax = plt.subplots(*args, **kw)
    fig.patch.set_facecolor(c["surface"])
    return fig, ax


def title(fig, c: dict, text: str, sub: str | None = None) -> None:
    fig.text(0.015, 0.975, text, ha="left", va="top", fontsize=14, fontweight="bold", color=c["text"])
    if sub:
        fig.text(0.015, 0.925, sub, ha="left", va="top", fontsize=10.5, color=c["muted"])


def save(fig, name: str, theme: str) -> Path:
    MEDIA.mkdir(parents=True, exist_ok=True)
    path = MEDIA / (f"{name}.png" if theme == "light" else f"{name}-{theme}.png")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path.relative_to(ROOT))
    return path


def both(draw, name: str) -> None:
    """Call draw(c) -> fig for each theme and save it."""
    for theme, c in THEMES.items():
        save(draw(c), name, theme)


# ---------------------------------------------------------------- validation version 2

V2_FILE = "specimens/validation-v2.jsonl"


def all_runs() -> dict[tuple[str, str], dict]:
    """Every specimen run keyed by (name, axis): the five version 1 runs plus the version 2 runs."""
    out = dict(specimen_runs())
    for r in rows(V2_FILE):
        key = (r["name"], r["axis"])
        assert key not in out, key
        out[key] = r
    return out


def regimes(name: str) -> dict[str, str]:
    """The protocol's scoring groups for one test (docs/validation-protocol.md)."""
    sp = SPEC[name]
    return {
        "Brace end": "sway" if sp.brace == "sway" else "held out of plane",
        "Brace angle": "30 deg" if sp.outline == "AP" else "45 deg",
        "Thickness": "thin" if sp.t <= 6.7 else "thick",
        "Series": {"HC": "Hu"}.get(sp.series, sp.series if sp.series != "MP" else "MP3B"),
        "Specimen history": "second test" if "second test" in sp.note else "first test",
    }


def stats(ratios) -> dict:
    """Mean of predicted / test, its COV, mean absolute error, counts within 10% and 15%."""
    import numpy as np

    x = np.asarray(ratios, dtype=float)
    e = np.abs(x - 1)
    return {
        "n": len(x),
        "mean": float(x.mean()),
        "cov": float(x.std(ddof=1) / x.mean()) if len(x) > 1 else float("nan"),
        "mae_pct": float(100 * e.mean()),
        "within10": int(np.sum(e <= 0.10 + 1e-12)),
        "within15": int(np.sum(e <= 0.15 + 1e-12)),
    }
