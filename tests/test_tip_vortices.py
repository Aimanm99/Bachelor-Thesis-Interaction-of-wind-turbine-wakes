"""V7 of docs/validation-protocol.md: tip-vortex detection at 1D, 35 cm (thesis §5.2.2)."""
from pathlib import Path

import numpy as np
import pytest

from thesis_analysis.hotwire import read_voltage, tip_vortex_events

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data/raw/hotwire/wake_pitched_blades_2024-12-10/x1D"
FILE = FOLDER / "y+035cm.tdms"

# Thesis Table 5.1: time [s], hot-wire value [V], Z-score
TABLE_5_1 = [(2.493, 1.052, -2.620), (2.548, 1.639, 2.183),
             (2.596, 1.721, 2.853), (2.637, 1.035, -2.758)]


def test_v7_table_5_1_rows_reproduced():
    e = read_voltage(FILE)
    z = (e - e.mean()) / e.std(ddof=1)
    for t, v, zz in TABLE_5_1:
        i = int(round(t * 1000))
        assert round(e[i], 3) == v
        assert round(z[i], 3) == zz


@pytest.mark.xfail(strict=True, reason=(
    "The registered rule (|Z| > 2, new vortex only if > 0.04 s after the previous counted "
    "one) gives 78 events at +35 cm and 55 at -35 cm, not the 83 reported in the thesis. "
    "The thesis does not specify its grouping rule further; no other rule was tried."))
def test_v7_vortex_count():
    counts = {side: len(tip_vortex_events(read_voltage(FOLDER / f"y{side}035cm.tdms")))
              for side in "+-"}
    assert 83 in counts.values(), counts


def test_vortex_gap_rule_uses_whole_samples():
    # Two outliers exactly 40 samples (0.04 s) apart are one vortex, 41 samples apart two.
    e = np.zeros(1000)
    e[[100, 140, 181]] = 50.0
    assert list((tip_vortex_events(e)["time_s"] * 1000).round().astype(int)) == [100, 181]
