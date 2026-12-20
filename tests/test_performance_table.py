"""Consistency of the archived 0-degree performance table (data/derived).

Records disagreement D4 of docs/reproducibility.md as a regression check: the
lambda column is the reference, and the archived RPM labels of rows 4 to 9 are
25 RPM below the speed implied by lambda.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from thesis_analysis import tip_speed_ratio

TABLE = Path(__file__).resolve().parents[1] / "data/derived/performance_blades_0deg.csv"


def test_implied_rpm_reproduces_lambda():
    t = pd.read_csv(TABLE)
    assert np.allclose(tip_speed_ratio(t.rpm_implied_by_lambda), t["lambda"], rtol=0, atol=1e-8)


def test_archived_rpm_offset_is_confined_to_rows_4_to_9():
    t = pd.read_csv(TABLE)
    offset = t.rpm_implied_by_lambda - t.rpm_as_archived
    assert list(offset[offset != 0].index + 1) == [4, 5, 6, 7, 8, 9]
    assert set(offset[offset != 0]) == {25}
