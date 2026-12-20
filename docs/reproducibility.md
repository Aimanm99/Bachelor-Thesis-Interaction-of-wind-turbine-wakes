# Reproducibility

This page states, result by result, how much of the thesis can be regenerated from this repository. It also lists every disagreement found between the thesis text, the archived files and the recomputed values. The criteria are defined in [validation-protocol.md](validation-protocol.md) and were committed before the checks were run.

## Scale

| Level | Meaning |
| --- | --- |
| R0 | No data or code available; only the statement in the thesis |
| R1 | Values available only as printed or plotted in the thesis (digitised) |
| R2 | Archived values computed by the authors, without the raw data behind them |
| R3 | Code and inputs available and runnable; the published values are not regenerated |
| R4 | Published values regenerated here from raw data or original inputs, within the protocol tolerances |
| R5 | R4, and also checked automatically in continuous integration on a clean machine |

## Status by result

| Result (thesis section) | Level | Evidence |
| --- | --- | --- |
| Hot-wire calibration, U = 0.2293E⁴ − 0.7118E³ + 1.8082E² − 0.4132E (§4.2.4) | **R5** | Refit from the 11 raw files: every coefficient within 5·10⁻⁵ (V3b); mean voltages equal to the authors' sheet to 10⁻⁹ V (V3a); R² = 0.99998 |
| Wake mean speed and turbulence intensity, 1D–4D (Figs. 5.4, 5.5) | **R5** | 110 raw records processed with the thesis calibration (V4); profiles agree with the thesis figures within graph-reading precision |
| Tip-vortex samples, Table 5.1 (§5.2.2) | **R5** | The four printed rows (time, voltage, Z-score) are reproduced exactly as samples of the raw 1D, +35 cm record (V7). The detector as registered reports the first sample above the threshold in each group, 1–3 ms before these rows (D5) |
| Tip-vortex count, 83 in 10 s (§5.2.2) | R3 | Not reproduced: the stated rule gives 78 (V7, see D5) |
| BEM solver and run script | **R5** for the last archived run | Re-run equal to the archived output to 10⁻¹⁶ (V1) |
| BEM Cp and Ct curves, pitch −3° and 0° to +5° (Figs. 3.5–3.7, 5.1–5.3) | R3 | Archived outputs consistent with the text (V2) and identical to the curves in Figs. 5.1–5.3 (V5a), but not regenerated: the configuration that produced them was not archived (D1) |
| Experimental Cp and Ct, blades at 0° (Fig. 5.2) | R2 | Authors' derived table; the raw thrust and current exports are not archived |
| Experimental Cp and Ct, blades at ≈4.5° (Figs. 5.1, 5.3) | R1 | Digitised from the thesis figures with a method validated on archived data (V5a, V5b) |
| Energy balance at 300 RPM (§5.3) | R2 | Arithmetic recomputed (V6); one input disagrees with the archived sheet (D3) |
| Motor torque constant Kt = 0.0334 Nm/A, thrust-sensor constant (§4.2.4) | R0 | Calibration data not archived |

The continuous-integration workflow in `.github/workflows/tests.yml` runs every check, including the BEM re-run, on every push. It passes on GitHub, so the rows regenerated here are R5.

## Disagreements found

These are reported, not corrected. The thesis is quoted as written.

**D1: BEM configuration of the thesis outputs.** None of the configurations tried reproduces the archived BEM outputs:

- the archived solver at rotor radius 0.30 or 0.31 m;
- the local Reynolds number either capped to the polar range or fixed at 40,000, as §3.2 suggests.

Details are in [`bem/README.md`](../bem/README.md). The search was stopped on purpose, so that no agreement could be produced by trial and error.

**D2: peak values in the conclusions.** The conclusions (§6.1) give three peak values. Here they are against the data behind the figures:

| Quantity | §6.1 | Archived or digitised data | Figure |
| --- | --- | --- | --- |
| BEM maximum Cp | 0.34 | Archived BEM outputs: 0.322 (0°), 0.329 (+1°, highest of the sweep) | Figs. 3.5, 5.1 |
| Blades at 0°, maximum Cp | 0.27 | 0.233 at λ = 5.65 | Fig. 5.2 |
| Calibrated blades, maximum Cp | 0.33 | 0.342 at λ = 5.03 (digitised) | Fig. 5.1 |

The section 5 figures agree with the data. The authors have confirmed the thesis values. This repository therefore quotes each number with its source, and does not replace one with the other.

**D3: battery power in the energy balance.** The text gives I_batt = 0.13 A at 300 RPM, so V_batt·I_batt = 14.4 × 0.13 = 1.872 W. Eq. 5.12 uses 1.728 W, which equals 14.4 × 0.12 A, the value in the archived battery-current sheet at 300 RPM. With 1.872 W the balance reads 2.522 ≈ 2.422 W instead of 2.378 ≈ 2.42 W. The conclusion of §5.3, that there is no net regeneration, holds either way. All other printed results of eqs. 5.7–5.13 are reproduced.

**D4: rotor-speed column of the 0° performance table.** In the archived table, the rotor-speed labels of rows 4 to 9 are each 25 RPM below the speed implied by their tip-speed ratio. The figures use the tip-speed ratio. See [`data/README.md`](../data/README.md).

**D5: tip-vortex count.** The raw record behind Table 5.1 is the one at +35 cm, since all four printed rows match it exactly. Applying the rule of §5.2.2 to it gives 78 vortices, against 83 in the thesis. On the −35 cm side it gives 55. The thesis does not describe its grouping of consecutive outliers in more detail, and no other rule was tried. The printed rows also differ from what the registered rule reports: it keeps the first sample above the threshold in each group (2.492, 2.545, 2.593 and 2.636 s), whereas Table 5.1 lists samples 1–3 ms later. The thesis therefore seems to report a different sample of each group, for example its largest |Z|.

**D6: rotor radius in the run script.** The last archived run script uses R = 0.31 m. The thesis and Table A.1 give a blade tip at 0.30 m. The solver shifts the blade stations to end at R, so the two values give different results (see D1).

**D7: blockage ratio.** The thesis states that the rotor area is more than 10 % of the tunnel cross-section (§5.2.1). With R = 0.30 m and the 1.8 m × 1.65 m section, the ratio is π·0.30²/(1.8·1.65) = 9.5 %; it is 10.2 % for R = 0.31 m. Either way the ratio is at the 10 % guideline the thesis cites, so the qualitative conclusion on confinement is unaffected.

**D8: sign of the battery current.** §5.3 states that power is always drawn from the battery. The archived battery-current sheet lists negative currents at 575, 600 and 650 RPM (−0.03, −0.04 and −0.07 A). The sign convention of the sheet is not recorded, so this is noted but not resolved.

## Low-speed limitation of the wake data

At 2D, 3D and 4D many points read below 1 m/s (15, 23 and 29 points), and TI reaches 91 % at 3D. Between 0 and 1 m/s the calibration has only two points, at 0 and 1 m/s, so the fourth-order polynomial is interpolating across a wide gap there. A single wire also cannot tell reversed flow from forward flow. For comparison, simple momentum theory with C_T ≈ 0.7 gives a far-wake speed of about 1.4 m/s at 2.5 m/s free stream (estimate made here, not in the thesis). Read the low-speed values and their turbulence intensities with this in mind. The thesis makes a similar remark for the hub region at 2D (§5.2.1).

## How to reproduce

```bash
pip install -r requirements.txt && pip install --no-deps -e .
python scripts/process_hotwire.py        # data/processed/*
python scripts/digitise_performance.py   # data/digitised/*
python scripts/make_figures.py           # results/figures/*
pytest -m "not slow"                     # all checks except the BEM re-run (~2 s)
pytest -m slow                           # BEM re-run, V1 (~6 min)
```

Versions used for the committed results are pinned in `requirements.txt`; `pip install -e ".[bem,test]"` also works but resolves unpinned versions.
