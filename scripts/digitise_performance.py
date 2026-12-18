"""Digitise the experimental Cp and Ct of the ~4.5 deg blades from thesis Figs. 5.1-5.3.

Usage:  python scripts/digitise_performance.py

Writes data/digitised/performance_blades_4p5deg.csv. The tip-speed ratio of
each point is not read from the image: each marker is matched to the nearest
tip-speed ratio of the archived 0 deg test grid (data/derived/
performance_blades_0deg.csv), which the thesis figures share.
Acceptance checks V5a and V5b are in tests/test_digitise.py.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from thesis_analysis.digitise import (calibrate_axes, find_markers, load_rgb,
                                      colour_mask)

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"
OUT = ROOT / "data" / "digitised" / "performance_blades_4p5deg.csv"

X_GRID = np.arange(2, 9)  # lambda gridlines 2..8 (axis line at 2)
CP_GRID = np.round(np.arange(0.40, -0.001, -0.05), 2)  # 0.40 .. 0.00
CT_GRID = np.round(np.arange(0.80, -0.001, -0.10), 1)  # 0.8 .. 0.0

# Series colours as drawn by Excel in the thesis figures (RGB)
BLUE_FIG51 = (11, 118, 160)
BLUE = (0, 112, 192)
BROWN = (128, 53, 14)
ERRORBAR = (89, 89, 89)
MARKER_TOL = 40
MARKER_OPEN = 6
SNAP_TOL = 0.05  # max |lambda_digitised - lambda_grid|


def figure_axes(name: str, y_grid):
    img = load_rgb(FIG / name)
    ax, ay = calibrate_axes(img, X_GRID, y_grid)
    return img, ax, ay


def markers(img, ax, ay, rgb):
    m = find_markers(img, rgb, tol=MARKER_TOL, open_=MARKER_OPEN)
    bottom_row = -ay.intercept / ay.slope  # row of y = 0
    m = m[m[:, 1] < bottom_row + 3]  # drop legend symbols below the plot
    return m, ax(m[:, 0]), ay(m[:, 1])


def error_bar(img, ay, col: float, row: float, half_width: int = 2):
    """Vertical extent of the error bar drawn through a marker, in data units."""
    mask = colour_mask(img, ERRORBAR, 12)
    c = int(round(col))
    column = mask[:, c - half_width:c + half_width + 1].any(axis=1)
    r = int(round(row))
    if not column[r - 12:r + 13].any():
        return np.nan, np.nan
    rows = np.flatnonzero(column)
    # contiguous run that passes the marker, allowing a gap for the marker itself
    above = rows[(rows <= r)]
    below = rows[(rows >= r)]
    top, bot = r, r
    for rr in above[::-1]:
        if top - rr > 16:
            break
        top = rr
    for rr in below:
        if rr - bot > 16:
            break
        bot = rr
    return float(ay(bot)), float(ay(top))  # (lower value, upper value)


def snap(lam_digitised, lam_grid):
    lam_grid = np.asarray(lam_grid)
    i = np.abs(lam_grid[None, :] - np.asarray(lam_digitised)[:, None]).argmin(axis=1)
    err = np.abs(lam_grid[i] - lam_digitised)
    if np.any(err > SNAP_TOL):
        raise ValueError(f"marker off the test grid by {err.max():.3f}")
    return i


def digitise() -> pd.DataFrame:
    grid = pd.read_csv(ROOT / "data" / "derived" / "performance_blades_0deg.csv")
    lam = grid["lambda"].to_numpy()

    out = pd.DataFrame({"lambda": lam})

    img, ax, ay = figure_axes("fig5-1-cp-experiment-vs-bem.png", CP_GRID)
    px, x, y = markers(img, ax, ay, BLUE_FIG51)
    i = snap(x, lam)
    out.loc[i, "cp"] = y
    bars = [error_bar(img, ay, c, r) for c, r in px]
    out.loc[i, "cp_errbar_low"] = [b[0] for b in bars]
    out.loc[i, "cp_errbar_high"] = [b[1] for b in bars]

    img, ax, ay = figure_axes("fig5-2-cp-pitch-comparison.png", CP_GRID)
    _, x, y = markers(img, ax, ay, BLUE)
    out.loc[snap(x, lam), "cp_fig5_2"] = y

    img, ax, ay = figure_axes("fig5-3-ct-experiment-vs-bem.png", CT_GRID)
    px, x, y = markers(img, ax, ay, BLUE)
    i = snap(x, lam)
    out.loc[i, "ct"] = y
    bars = [error_bar(img, ay, c, r) for c, r in px]
    out.loc[i, "ct_errbar_low"] = [b[0] for b in bars]
    out.loc[i, "ct_errbar_high"] = [b[1] for b in bars]
    return out


def main() -> None:
    df = digitise()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, float_format="%.4f")
    print(df.round(4).to_string(index=False))
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
