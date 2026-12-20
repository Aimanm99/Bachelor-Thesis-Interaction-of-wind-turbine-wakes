"""Recover plotted values from the raster performance figures of the thesis.

The raw thrust and controller-current exports for the ≈4.5° blades are not in
the project archive, so their Cp and Ct values are known only from thesis
Figs. 5.1–5.3. This module reads those charts at pixel level:

1. The light-grey gridlines and the axis line are located. Their known data
   values give a linear pixel-to-data map, fitted by least squares.
2. Series markers are isolated by colour. A morphological closing bridges the
   thin error bars drawn across the markers. An opening with a structuring
   element wider than the connecting lines removes the lines and keeps the
   markers. The marker centroid gives the value.
3. Continuous curves (BEM) are read column by column as the mean row of the
   pixels with the curve colour.

The result is a digitisation, not a measurement. Its accuracy is checked
against archived data plotted in the same figures (``docs/validation-protocol.md``,
V5a and V5b).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

GRID_GREY = (217, 217, 217)
AXIS_GREY = (191, 191, 191)


def load_rgb(path: str | Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).astype(int)


def colour_mask(img: np.ndarray, rgb, tol: int = 12) -> np.ndarray:
    return np.abs(img - np.asarray(rgb)).sum(axis=2) <= tol


def _line_centres(profile: np.ndarray, threshold: int) -> list[float]:
    """Centres of runs of consecutive indices where *profile* > threshold."""
    idx = np.flatnonzero(profile > threshold)
    if idx.size == 0:
        return []
    runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [float(r.mean()) for r in runs]


@dataclass(frozen=True)
class Axis:
    """Linear map pixel -> data for one axis, with the fit residual."""

    slope: float
    intercept: float
    max_residual: float  # in data units

    def __call__(self, pixel):
        return self.slope * np.asarray(pixel, dtype=float) + self.intercept


def _fit_axis(pixels: list[float], values: list[float]) -> Axis:
    p = np.asarray(pixels)
    v = np.asarray(values)
    slope, intercept = np.polyfit(p, v, 1)
    resid = np.max(np.abs(slope * p + intercept - v))
    return Axis(float(slope), float(intercept), float(resid))


def calibrate_axes(img: np.ndarray, x_values, y_values) -> tuple[Axis, Axis]:
    """Fit pixel->data maps from gridlines and axis lines.

    *x_values* are the data values of the vertical lines from left to right
    (axis line included), *y_values* those of the horizontal lines from top
    to bottom (axis line included).
    """
    grid = colour_mask(img, GRID_GREY, 6) | colour_mask(img, AXIS_GREY, 6)
    h, w = grid.shape
    rows = _line_centres(grid.sum(axis=1), int(0.3 * w))
    cols = _line_centres(grid.sum(axis=0), int(0.3 * h))
    if len(rows) != len(y_values) or len(cols) != len(x_values):
        raise ValueError(
            f"found {len(cols)} vertical and {len(rows)} horizontal lines, "
            f"expected {len(x_values)} and {len(y_values)}"
        )
    return _fit_axis(cols, list(x_values)), _fit_axis(rows, list(y_values))


def find_markers(img: np.ndarray, rgb, tol: int = 12, close: int = 5, open_: int = 9,
                 min_area: int = 20) -> np.ndarray:
    """Pixel centroids (col, row) of the markers drawn in colour *rgb*."""
    mask = colour_mask(img, rgb, tol)
    mask = ndimage.binary_closing(mask, structure=np.ones((close, close)))
    mask = ndimage.binary_opening(mask, structure=np.ones((open_, open_)))
    labels, n = ndimage.label(mask)
    if n == 0:
        return np.empty((0, 2))
    idx = np.arange(1, n + 1)
    areas = ndimage.sum(mask, labels, idx)
    centres = ndimage.center_of_mass(mask, labels, idx)
    keep = [(c[1], c[0]) for c, a in zip(centres, areas) if a >= min_area]
    return np.array(sorted(keep)) if keep else np.empty((0, 2))


def trace_curve(img: np.ndarray, rgb, tol: int = 12, min_pixels: int = 1) -> np.ndarray:
    """(col, mean row) of every pixel column containing colour *rgb*."""
    mask = colour_mask(img, rgb, tol)
    out = []
    for col in np.flatnonzero(mask.sum(axis=0) >= min_pixels):
        out.append((col, np.flatnonzero(mask[:, col]).mean()))
    return np.array(out, dtype=float)
