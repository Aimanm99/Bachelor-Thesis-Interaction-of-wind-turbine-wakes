"""V5a and V5b of docs/validation-protocol.md: accuracy of the figure digitisation."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import digitise_performance as dp
from thesis_analysis.digitise import trace_curve

ROOT = Path(__file__).resolve().parents[1]
BEM = ROOT / "bem" / "outputs" / "thesis"
ORANGE = (233, 113, 50)
BLACK = (38, 38, 38)


def _curve(fig, y_grid, rgb, csv, column):
    img, ax, ay = dp.figure_axes(fig, y_grid)
    top_row = (y_grid[0] - ay.intercept) / ay.slope
    bottom_row = -ay.intercept / ay.slope
    pts = trace_curve(img, rgb, tol=12)
    lam, val = ax(pts[:, 0]), ay(pts[:, 1])
    ref = pd.read_csv(BEM / csv)
    inside = (pts[:, 1] > top_row) & (pts[:, 1] < bottom_row) & \
             (lam >= ref.Lambda.min()) & (lam <= ref.Lambda.max())
    expected = np.interp(lam[inside], ref.Lambda, ref[column])
    return np.abs(val[inside] - expected), inside.sum()


@pytest.mark.parametrize(
    "fig, grid, rgb, csv, column, tol",
    [
        ("fig5-1-cp-experiment-vs-bem.png", dp.CP_GRID, ORANGE, "bem_pitch_+1deg.csv", "Cp", 0.005),
        ("fig5-2-cp-pitch-comparison.png", dp.CP_GRID, ORANGE, "bem_pitch_+1deg.csv", "Cp", 0.005),
        ("fig5-2-cp-pitch-comparison.png", dp.CP_GRID, BLACK, "bem_pitch_-3deg.csv", "Cp", 0.005),
        ("fig5-3-ct-experiment-vs-bem.png", dp.CT_GRID, ORANGE, "bem_pitch_+1deg.csv", "Ct", 0.010),
    ],
)
def test_v5a_axis_calibration_against_archived_bem(fig, grid, rgb, csv, column, tol):
    err, n = _curve(fig, grid, rgb, csv, column)
    assert n > 300, "curve not found"
    assert np.median(err) <= tol


def test_v5b_markers_against_archived_0deg_table():
    ref = pd.read_csv(ROOT / "data" / "derived" / "performance_blades_0deg.csv")
    img, ax, ay = dp.figure_axes("fig5-2-cp-pitch-comparison.png", dp.CP_GRID)
    _, lam, cp = dp.markers(img, ax, ay, dp.BROWN)
    i = dp.snap(lam, ref["lambda"])
    assert len(np.unique(i)) == len(ref) == 13
    assert np.max(np.abs(cp - ref["cp"].to_numpy()[i])) <= 0.005


def test_published_digitised_file_is_current():
    published = pd.read_csv(ROOT / "data" / "digitised" / "performance_blades_4p5deg.csv")
    fresh = dp.digitise().round(4)
    pd.testing.assert_frame_equal(published, fresh, check_exact=False, atol=1e-4, rtol=0)
