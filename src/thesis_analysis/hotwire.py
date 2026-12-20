"""Hot-wire calibration and wake statistics (thesis §4.2.4 and §5.2).

The thesis converts the anemometer voltage E [V] to wind speed U [m/s] with
a fourth-order polynomial without a constant term, fitted to the mean voltages
of the calibration runs:

    U = 0.2293 E^4 - 0.7118 E^3 + 1.8082 E^2 - 0.4132 E

Turbulence intensity is TI = sigma_U / mean(U) (eq. 5.1). Fig. 5.6 also
normalises sigma_U by the free-stream speed of 2.5 m/s.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
from nptdms import TdmsFile

#: Calibration coefficients printed in the thesis (§4.2.4), highest power first.
THESIS_CALIBRATION = (0.2293, -0.7118, 1.8082, -0.4132)
FREE_STREAM_SPEED = 2.5  # m/s, tunnel set point


def read_voltage(path: str | Path) -> np.ndarray:
    """Return the hot-wire voltage samples of one FlexLogger TDMS file.

    Each file holds one voltage channel in the group ``Log``. It is named
    ``calibration3`` in the calibration files and ``hotwire`` in the wake files.
    """
    channels = TdmsFile.read(path)["Log"].channels()
    if len(channels) != 1:
        raise ValueError(f"{path}: expected one channel in group 'Log'")
    return channels[0][:].astype(float)


def fit_calibration(voltage: np.ndarray, speed: np.ndarray) -> tuple[float, ...]:
    """Least-squares fit U = c4 E^4 + c3 E^3 + c2 E^2 + c1 E (no intercept).

    Returns (c4, c3, c2, c1), highest power first, as printed in the thesis.
    """
    voltage = np.asarray(voltage, dtype=float)
    design = np.column_stack([voltage**4, voltage**3, voltage**2, voltage])
    coeffs, *_ = np.linalg.lstsq(design, np.asarray(speed, dtype=float), rcond=None)
    return tuple(float(c) for c in coeffs)


def voltage_to_speed(voltage: np.ndarray, coeffs=THESIS_CALIBRATION) -> np.ndarray:
    """Apply the no-intercept fourth-order calibration polynomial."""
    c4, c3, c2, c1 = coeffs
    e = np.asarray(voltage, dtype=float)
    return ((c4 * e + c3) * e + c2) * e * e + c1 * e


_CAL_NAME = re.compile(r"U_(\d+\.\d)mps\.tdms$")
_WAKE_NAME = re.compile(r"y([+-]\d{3})cm\.tdms$")


def _match(pattern: re.Pattern, path: Path) -> str:
    match = pattern.search(path.name)
    if match is None:
        raise ValueError(f"{path}: file name does not match {pattern.pattern!r}")
    return match.group(1)


def calibration_points(folder: str | Path) -> pd.DataFrame:
    """Mean voltage of every calibration file in *folder*, sorted by speed."""
    rows = []
    for path in sorted(Path(folder).glob("U_*mps.tdms")):
        speed = float(_match(_CAL_NAME, path))
        e = read_voltage(path)
        rows.append({"speed_mps": speed, "mean_voltage_V": e.mean(), "n_samples": e.size})
    return pd.DataFrame(rows).sort_values("speed_mps", ignore_index=True)


def wake_profiles(folder: str | Path, coeffs=THESIS_CALIBRATION) -> pd.DataFrame:
    """Mean speed and turbulence intensity at every traverse point.

    *folder* contains one sub-folder per downstream station (``x1D`` ...),
    each with one TDMS file per lateral position ``y{+/-NNN}cm.tdms``.
    """
    rows = []
    for station in sorted(Path(folder).glob("x*D")):
        x_d = int(station.name[1:-1])
        for path in station.glob("y*cm.tdms"):
            y_cm = int(_match(_WAKE_NAME, path))
            u = voltage_to_speed(read_voltage(path), coeffs)
            mean, std = u.mean(), u.std(ddof=0)
            rows.append(
                {
                    "x_over_D": x_d,
                    "y_cm": y_cm,
                    "n_samples": u.size,
                    "u_mean_mps": mean,
                    "u_std_mps": std,
                    "ti_local_pct": 100.0 * std / mean,
                    "ti_freestream_pct": 100.0 * std / FREE_STREAM_SPEED,
                }
            )
    return pd.DataFrame(rows).sort_values(["x_over_D", "y_cm"], ignore_index=True)


def tip_vortex_events(voltage: np.ndarray, sample_rate: float = 1000.0,
                      z_threshold: float = 2.0, min_gap_s: float = 0.04) -> pd.DataFrame:
    """Detect tip-vortex passages as in thesis §5.2.2.

    Samples whose Z-score magnitude exceeds *z_threshold* are outliers. An
    outlier is counted as a new vortex only if it lies more than *min_gap_s*
    after the previous counted one; the gap is compared in whole samples, so
    that floating-point rounding cannot decide it. The Z-score uses the sample
    standard deviation of the whole 10 s record. The sample reported for each
    vortex is the first one above the threshold.
    """
    e = np.asarray(voltage, dtype=float)
    z = (e - e.mean()) / e.std(ddof=1)
    t = np.arange(e.size) / sample_rate
    min_gap = int(round(min_gap_s * sample_rate))
    events, last = [], None
    for i in np.flatnonzero(np.abs(z) > z_threshold):
        if last is None or i - last > min_gap:
            events.append(i)
            last = i
    idx = np.array(events, dtype=int)
    return pd.DataFrame({"time_s": t[idx], "voltage_V": e[idx], "z_score": z[idx],
                         "type": np.where(z[idx] > 0, "Maxima", "Minima")})
