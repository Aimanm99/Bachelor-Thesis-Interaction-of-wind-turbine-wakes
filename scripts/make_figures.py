"""Regenerate the result figures from the data files in this repository.

Usage:  python scripts/make_figures.py

Every figure is drawn from the CSV files in bem/outputs, data/derived,
data/digitised and data/processed. No value is typed in by hand.
Output: results/figures/*.png
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from thesis_analysis import hotwire  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BEM = ROOT / "bem" / "outputs" / "thesis"
DATA = ROOT / "data"
OUT = ROOT / "results" / "figures"

# Visual identity: two categorical slots and one ordinal blue ramp, recessive axes.
BLUE, ORANGE = "#257de0", "#f47230"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
PITCH_RAMP = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0f4a96", "#0e3d7e"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.edgecolor": TEXT2,
    "axes.labelcolor": TEXT,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlecolor": TEXT,
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": TEXT2,
    "ytick.color": TEXT2,
    "legend.frameon": False,
    "legend.labelcolor": TEXT,
    "lines.linewidth": 2,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "figure.facecolor": "white",
})


def _note(fig, text, y=-0.02):
    fig.text(0.01, y, text, ha="left", va="top", fontsize=8, color=TEXT2, wrap=True)


def performance():
    exp45 = pd.read_csv(DATA / "digitised" / "performance_blades_4p5deg.csv")
    exp0 = pd.read_csv(DATA / "derived" / "performance_blades_0deg.csv")
    b1 = pd.read_csv(BEM / "bem_pitch_+1deg.csv")
    bm3 = pd.read_csv(BEM / "bem_pitch_-3deg.csv")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, col, ylab, title in [
        (axes[0], "cp", "Power coefficient $C_P$", "Power coefficient"),
        (axes[1], "ct", "Thrust coefficient $C_T$", "Thrust coefficient"),
    ]:
        bcol = col.capitalize()
        ax.plot(b1.Lambda, b1[bcol], color=BLUE, ls="--", label="BEM, pitch +1°")
        ax.plot(bm3.Lambda, bm3[bcol], color=ORANGE, ls="--", label="BEM, pitch −3°")
        lo, hi = exp45[f"{col}_errbar_low"], exp45[f"{col}_errbar_high"]
        yerr = np.vstack([exp45[col] - lo, hi - exp45[col]])
        ax.errorbar(exp45["lambda"], exp45[col], yerr=np.nan_to_num(yerr), fmt="o", ms=6,
                    color=BLUE, mec="white", mew=1, ecolor=BLUE, elinewidth=1, capsize=2,
                    label="Experiment, blades ≈4.5° (digitised)")
        ax.plot(exp0["lambda"], exp0[col], "s", ms=6, color=ORANGE, mec="white", mew=1,
                label="Experiment, blades 0° (archived)")
        ax.set_xlabel("Tip-speed ratio λ")
        ax.set_ylabel(ylab)
        ax.set_title(title)
        ax.set_xlim(2.2, 8.5)
        ax.set_ylim(0, None)
    axes[0].axhline(16 / 27, color=TEXT2, lw=1, ls=":")
    axes[0].text(2.3, 16 / 27 - 0.005, "Betz limit 16/27", va="top", fontsize=8, color=TEXT2)
    axes[0].set_ylim(0, 0.62)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.0))
    fig.subplots_adjust(bottom=0.27, wspace=0.25)
    _note(fig, "V0 = 2.5 m/s. As in the thesis (§5.1.1), the ≈4.5° blades are compared with the BEM optimum (+1°) "
               "and the 0° blades with BEM 4° below it (−3°). Error bars as drawn in thesis Figs. 5.1 and 5.3.",
          y=-0.04)
    fig.savefig(OUT / "performance_cp_ct.png")
    plt.close(fig)


def pitch_sweep():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for k, p in enumerate(range(0, 6)):
        name = "bem_pitch_0deg.csv" if p == 0 else f"bem_pitch_+{p}deg.csv"
        df = pd.read_csv(BEM / name)
        for ax, col in zip(axes, ("Cp", "Ct")):
            ax.plot(df.Lambda, df[col], color=PITCH_RAMP[k])
            ax.annotate(f"{p:+d}°" if p else "0°", (df.Lambda.iloc[-1], df[col].iloc[-1]),
                        xytext=(4, {0: 5, 1: -4}.get(p, 0) if col == "Cp" else 0),
                        textcoords="offset points", va="center",
                        fontsize=8, color=TEXT)
    axes[0].set_title("BEM power coefficient by blade pitch")
    axes[1].set_title("BEM thrust coefficient by blade pitch")
    axes[0].set_ylabel("$C_P$")
    axes[1].set_ylabel("$C_T$")
    for ax in axes:
        ax.set_xlabel("Tip-speed ratio λ")
        ax.set_xlim(2.4, 8.8)
        ax.axhline(0, color=TEXT2, lw=0.8)
    _note(fig, "Archived outputs of the thesis BEM runs (bem/outputs/thesis), V0 = 2.5 m/s, "
               "measured blade geometry, DTU SD7003 polars.")
    fig.savefig(OUT / "bem_pitch_sweep.png")
    plt.close(fig)


def calibration():
    pts = pd.read_csv(DATA / "processed" / "hotwire_calibration_points.csv")
    e = np.linspace(pts.mean_voltage_V.min(), 1.8, 200)
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.plot(e, hotwire.voltage_to_speed(e), color=BLUE,
            label="Thesis fit: U = 0.2293E⁴ − 0.7118E³ + 1.8082E² − 0.4132E")
    ax.plot(pts.mean_voltage_V, pts.speed_mps, "o", ms=7, color=ORANGE, mec="white", mew=1,
            label="Mean of each 10 s record (raw TDMS)")
    ax.set_xlabel("Anemometer voltage E [V]")
    ax.set_ylabel("Wind speed U [m/s]")
    ax.set_title("Hot-wire calibration, 10 Dec 2024")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_xlim(0, 1.8)
    ax.set_ylim(0, 3.3)
    fig.savefig(OUT / "hotwire_calibration.png")
    plt.close(fig)


def wake():
    df = pd.read_csv(DATA / "processed" / "wake_profiles_pitched_blades.csv")
    fig, axes = plt.subplots(2, 4, figsize=(12, 5.6), sharex=True, sharey="row")
    for j, x in enumerate(sorted(df.x_over_D.unique())):
        d = df[df.x_over_D == x]
        for i, (col, colour) in enumerate([("u_mean_mps", BLUE), ("ti_local_pct", ORANGE)]):
            ax = axes[i, j]
            ax.axvspan(-30, 30, color="#f2f2f2", lw=0, zorder=0)
            ax.plot(d.y_cm, d[col], color=colour, marker="o", ms=4, lw=1.5)
            if i == 0:
                ax.axhline(2.5, color=TEXT2, lw=1, ls=":")
                ax.set_title(f"{x}D downstream")
        axes[1, j].set_xlabel("Lateral position y [cm]")
    axes[0, 0].set_ylabel("Mean speed [m/s]")
    axes[1, 0].set_ylabel("Turbulence intensity σ/U [%]")
    axes[0, 0].text(-68, 2.55, "free stream 2.5 m/s", fontsize=8, color=TEXT2, va="bottom")
    axes[0, 0].text(0, 0.1, "rotor", fontsize=8, color=TEXT2, ha="center")
    fig.subplots_adjust(hspace=0.15, wspace=0.08)
    _note(fig, "Blades ≈4.5°, 425 RPM (λ ≈ 5.3), V0 = 2.5 m/s, 10 000 samples at 1 kHz per point. "
               "Shaded band: rotor disc (±30 cm). Speeds below 1 m/s lie in the calibration "
               "interval spanned only by the 0 and 1 m/s points.")
    fig.savefig(OUT / "wake_profiles.png")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    performance()
    pitch_sweep()
    calibration()
    wake()
    print("figures written to", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
