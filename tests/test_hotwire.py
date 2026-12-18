"""V3a, V3b and V4 of docs/validation-protocol.md: hot-wire calibration and wake."""
from pathlib import Path

import numpy as np
import pandas as pd

from thesis_analysis import hotwire

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "hotwire"


def test_v3a_mean_voltages_match_archived_calibration_sheet():
    points = hotwire.calibration_points(RAW / "calibration_2024-12-10")
    sheet = pd.read_csv(ROOT / "data" / "derived" / "hotwire_calibration_sheet_2024-12-10.csv")
    merged = points.merge(sheet, on="speed_mps", suffixes=("", "_sheet"))
    assert len(merged) == len(sheet) == 11
    assert np.max(np.abs(merged.mean_voltage_V - merged.mean_voltage_V_sheet)) <= 1e-9


def test_v3b_refit_reproduces_thesis_polynomial():
    points = hotwire.calibration_points(RAW / "calibration_2024-12-10")
    coeffs = hotwire.fit_calibration(points.mean_voltage_V, points.speed_mps)
    assert np.max(np.abs(np.array(coeffs) - np.array(hotwire.THESIS_CALIBRATION))) <= 5e-5


def test_v4_processed_wake_profiles_recompute_exactly():
    fresh = hotwire.wake_profiles(RAW / "wake_pitched_blades_2024-12-10")
    stored = pd.read_csv(ROOT / "data" / "processed" / "wake_profiles_pitched_blades.csv")
    assert list(fresh.columns) == list(stored.columns)
    assert len(fresh) == len(stored) == 110
    assert (fresh.n_samples == 10_000).all()
    num = fresh.select_dtypes("number").to_numpy(float)
    assert np.max(np.abs(num - stored.to_numpy(float))) <= 1e-12


def test_polynomial_evaluation_matches_numpy():
    e = np.linspace(0.2, 1.8, 50)
    expected = np.polyval(list(hotwire.THESIS_CALIBRATION) + [0.0], e)
    assert np.allclose(hotwire.voltage_to_speed(e), expected, rtol=0, atol=1e-12)
