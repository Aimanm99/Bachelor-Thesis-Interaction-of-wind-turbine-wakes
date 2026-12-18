"""Process the raw hot-wire files: calibration fit and wake profiles.

Usage:  python scripts/process_hotwire.py

Inputs  data/raw/hotwire/calibration_2024-12-10/*.tdms
        data/raw/hotwire/wake_pitched_blades_2024-12-10/x*D/*.tdms
Outputs data/processed/hotwire_calibration_points.csv
        data/processed/hotwire_calibration_fit.csv
        data/processed/wake_profiles_pitched_blades.csv

The wake profiles use the calibration polynomial as printed in the thesis,
which is also what the refit reproduces (criterion V3b).
"""
from pathlib import Path

import numpy as np
import pandas as pd

from thesis_analysis import hotwire

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "hotwire"
OUT = ROOT / "data" / "processed"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    points = hotwire.calibration_points(RAW / "calibration_2024-12-10")
    points.to_csv(OUT / "hotwire_calibration_points.csv", index=False)

    coeffs = hotwire.fit_calibration(points.mean_voltage_V, points.speed_mps)
    fitted = hotwire.voltage_to_speed(points.mean_voltage_V, coeffs)
    resid = points.speed_mps - fitted
    r2 = 1 - (resid**2).sum() / ((points.speed_mps - points.speed_mps.mean()) ** 2).sum()
    fit = pd.DataFrame(
        {
            "term": ["E^4", "E^3", "E^2", "E^1"],
            "refit": coeffs,
            "thesis": hotwire.THESIS_CALIBRATION,
        }
    )
    fit.to_csv(OUT / "hotwire_calibration_fit.csv", index=False, float_format="%.6f")
    print(fit.to_string(index=False))
    print(f"R^2 = {r2:.6f}, max |residual| = {np.abs(resid).max():.4f} m/s")

    wake = hotwire.wake_profiles(RAW / "wake_pitched_blades_2024-12-10")
    # full precision, so that criterion V4 (exact re-computation) can be checked
    wake.to_csv(OUT / "wake_profiles_pitched_blades.csv", index=False)
    print(f"wake points: {len(wake)} at x/D = {sorted(wake.x_over_D.unique())}")


if __name__ == "__main__":
    main()
