# Validation protocol

This protocol sets the acceptance criteria for every automated check in this repository. They were fixed and committed **before** the checks were implemented and run. A check that fails is reported as a failure. Tolerances are not adjusted afterwards, and no input is changed to make a result agree.

## Principles

1. **Original material only.** The checks use the BEM solver, inputs and measurement files archived from the thesis work. No replacement solver, synthetic polar or invented measurement is used.
2. **Fixed tolerances.** Each tolerance is derived from the precision of its reference: machine precision for re-runs of the same code, and half a unit of the last printed digit for values printed in the thesis.
3. **Labelled provenance.** Every dataset is classed as raw, derived, archived output, transcribed or digitised. Digitised values are never presented as measurements.

## Criteria

| ID | Check | Reference | Acceptance criterion |
| --- | --- | --- | --- |
| V1 | The archived BEM solver and run script are re-run in their last archived configuration: pitch −3°, R = 0.31 m, measured blade, SD7003 polar with Re 20,000–100,300. | Archived output `simulation_data.csv` (same code, same inputs) | max \|ΔCp\|, \|ΔCt\|, \|ΔCq\| ≤ 1e-9 at all 30 tip-speed ratios |
| V2 | The archived BEM output for 0° pitch matches the peak quoted in the thesis. | Thesis §3.3.1: Cp = 0.32 at λ = 6.04 | \|Cp,max − 0.32\| ≤ 0.005 and \|λ(Cp,max) − 6.04\| ≤ 0.005 |
| V3a | Mean hot-wire voltage of each calibration file. | Archived calibration sheet (10 Dec 2024) | \|ΔE\| ≤ 1e-9 V |
| V3b | Least-squares 4th-order polynomial without intercept, U(E), through the calibration points. | Thesis §4.2.4: U = 0.2293E⁴ − 0.7118E³ + 1.8082E² − 0.4132E | every coefficient within 5e-5 of the printed value |
| V4 | Wake mean speed and turbulence intensity computed from the raw TDMS files with the V3b polynomial as printed in the thesis. | Values stored in `data/processed/` | exact re-computation (\|Δ\| ≤ 1e-12); agreement with thesis Figs. 5.4–5.5 is assessed visually and is not an automated criterion |
| V5a | Axis calibration of the digitised performance figures: the BEM curves of thesis Figs. 5.2 and 5.3 are digitised and compared with the archived BEM outputs they were plotted from (+1° and −3° pitch). | Archived `BEM pitchangles/` CSV files | median \|ΔCp\| ≤ 0.005; median \|ΔCt\| ≤ 0.010 |
| V5b | Point digitisation: the "Experimental 0°" markers of Fig. 5.2 are digitised and compared with the archived derived table for 0° blades. | Archived sheet *Testexperiment* | \|ΔCp\| ≤ 0.005 at every point |
| V6 | Energy-balance arithmetic of thesis eqs. 5.7–5.13, using the inputs printed in the thesis. | Thesis §5.3 | each printed result reproduced to its printed number of decimals |
| V7 | Tip-vortex count (thesis §5.2.2): hot-wire voltage at 1D, 35 cm from the axis; samples with \|Z-score\| > 2; a new vortex is counted only when more than 0.04 s after the previous counted one. Added on 18 Dec 2026, before it was first run. | Thesis: 83 vortices in 10 s; Table 5.1 rows at t = 2.493, 2.548, 2.596, 2.637 s | count equal to 83 on one side of the axis (+35 or −35 cm); the four rows of Table 5.1 reproduced to their printed decimals |

V1, V2, V3 and V4 restate agreements already observed during the audit of the archive that came before this repository update. Here they act as regression tests. V5 and V6 had not been run when this protocol was committed.

The digitised dataset for the ≈4.5° blades (thesis Figs. 5.1–5.3) is published only if V5a and V5b pass. The tip-speed ratio of each experimental point is not digitised. It is computed from the set rotor speed: λ = (2π·RPM/60)·R/V0, with R = 0.30 m and V0 = 2.5 m/s.

## Implementation notes (added after the checks were run; the criteria are unchanged)

- **Tip-speed ratio of the digitised points.** The paragraph above says that λ is computed from the set rotor speed. The archived rotor-speed column turned out to be inconsistent with the archived λ column ([reproducibility.md](reproducibility.md), D4). Each digitised marker is therefore assigned to the nearest value of the archived λ grid, and must lie within 0.05 of it. This grid is λ = 2π·RPM/60·R/V0 for the speeds 200 to 650 RPM implied by the λ column.
- **Results.** V1–V4, V5a and V5b pass. V6 passes except eq. 5.12 (battery power) and the left-hand side of eq. 5.13, which follows from it; V7 passes for Table 5.1 but not for the count. These failures are kept as strict expected failures in the test suite and are explained in [reproducibility.md](reproducibility.md), D3 and D5.
