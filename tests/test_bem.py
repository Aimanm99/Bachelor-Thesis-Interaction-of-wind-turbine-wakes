"""V1 and V2 of docs/validation-protocol.md: the archived BEM solver and its outputs."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "bem" / "outputs"


@pytest.mark.slow
def test_v1_rerun_reproduces_last_archived_run():
    sys.path.insert(0, str(ROOT / "bem"))
    from run_bem_sweep import run_sweep

    fresh = run_sweep()  # defaults = last archived configuration
    archived = pd.read_csv(OUTPUTS / "archived_last_run" / "simulation_data_pitch_-3deg_R0.31.csv")
    assert np.allclose(fresh["Lambda"], archived["Lambda"], rtol=0, atol=1e-12)
    for col in ("Cp", "Ct", "Cq"):
        assert np.max(np.abs(fresh[col] - archived[col])) <= 1e-9, col


def test_v2_archived_0deg_output_matches_thesis_peak():
    df = pd.read_csv(OUTPUTS / "thesis" / "bem_pitch_0deg.csv")
    i = df["Cp"].idxmax()
    assert abs(df.loc[i, "Cp"] - 0.32) <= 0.005
    assert abs(df.loc[i, "Lambda"] - 6.04) <= 0.005
