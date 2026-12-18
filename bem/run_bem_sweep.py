"""Run the thesis BEM solver over a tip-speed-ratio sweep.

Adapted from the run script ``sergioAndAiman.py`` (created by Fabio Pierella,
19 September 2024, Copyright (c) 2024 DTU Wind and Energy Systems), as modified
by Aiman Merzouk and Sergio Giannini during the thesis. Its computational
sequence is unchanged:

    read polar and blade -> Rotor(B = 3) -> for each TSR: set pitch,
    BEM(rotor, {TSR, V0}) -> calculateInductions() -> calculateForces()
    -> collect Cp, Ct, Cq

Differences from the archived script:

* input paths are relative to this folder (the original held an absolute
  path on the author's computer);
* radius, pitch, wind speed and TSR range are command-line options, with the
  archived values as defaults;
* interactive plots and per-TSR diagnostic files are not produced;
* the comparison with experimental data is not part of this script
  (see ``scripts/make_figures.py``).

The solver itself (``solver/bem.py``) is used unchanged.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # the solver imports pylab; no window is opened

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "solver"))

from bem import BEM, Airfoil, Blade, Rotor  # noqa: E402

BLADE_FILE = HERE / "inputs" / "blade_caliper_measured.csv"
POLAR_FILE = HERE / "inputs" / "sd7003_polar_dtu.csv"


def run_sweep(
    pitch_deg: float = -3.0,
    radius_m: float = 0.31,
    v0: float = 2.5,
    tsr_min: float = 2.5,
    tsr_max: float = 8.2,
    n_tsr: int = 30,
) -> pd.DataFrame:
    """Return Lambda, Cp, Ct, Cq for the requested operating conditions.

    Defaults reproduce the last archived configuration of the run script.
    """
    airfoil = Airfoil.read_csv(str(POLAR_FILE))
    airfoil.name = "sd7003"

    blade = Blade().read_csv(str(BLADE_FILE))
    blade.addAirfoil(airfoil)

    rotor = Rotor(radius=radius_m, blade=blade, numberOfBlades=3)

    tsr_values = np.linspace(tsr_min, tsr_max, n_tsr)
    cp, ct, cq = [], [], []
    for tsr in tsr_values:
        rotor.pitchAngle = pitch_deg
        solver = BEM(rotor, {"TSR": tsr, "V0": v0})
        solver.calculateInductions()
        solver.calculateForces()
        cp.append(solver.results["Cp"])
        ct.append(solver.results["Ct"])
        cq.append(solver.results["Cq"])

    return pd.DataFrame({"Lambda": tsr_values, "Cp": cp, "Ct": ct, "Cq": cq})


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pitch", type=float, default=-3.0, help="blade pitch [deg]")
    parser.add_argument("--radius", type=float, default=0.31, help="rotor radius [m]")
    parser.add_argument("--v0", type=float, default=2.5, help="wind speed [m/s]")
    parser.add_argument("--n-tsr", type=int, default=30, help="number of TSR values")
    parser.add_argument("--out", type=Path, required=True, help="output CSV file")
    args = parser.parse_args(argv)

    df = run_sweep(pitch_deg=args.pitch, radius_m=args.radius, v0=args.v0, n_tsr=args.n_tsr)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    i = int(df["Cp"].idxmax())
    print(f"wrote {args.out}: Cp max {df.Cp[i]:.4f} at lambda {df.Lambda[i]:.3f}")


if __name__ == "__main__":
    main()
