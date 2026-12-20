# Data

Each dataset belongs to exactly one provenance class. The class tells how far the values are from the instrument.

| Class | Meaning |
| --- | --- |
| **raw** | Files written by the acquisition software during the thesis |
| **derived** | Tables computed by the authors during the thesis and archived; the raw files behind them are not archived |
| **processed** | Computed in this repository from the raw files, by the code in `src/` and `scripts/` |
| **digitised** | Read from the raster figures of the thesis, because the underlying data are not archived |
| **transcribed** | Copied from a table printed in the thesis |

## Datasets

| Path | Class | Content | Source |
| --- | --- | --- | --- |
| `raw/hotwire/calibration_2024-12-10/U_<speed>mps.tdms` | raw | Hot-wire calibration, 11 speeds from 0 to 3 m/s, 10,000 samples at 1 kHz each | NI FlexLogger 2024 Q3, cDAQ-9171 with NI-9215, channel ai0 |
| `raw/hotwire/wake_pitched_blades_2024-12-10/x<n>D/y<±NNN>cm.tdms` | raw | Wake traverses at 1D (23 points, −50 to +60 cm) and 2D, 3D and 4D (29 points each, −70 to +70 cm); blades ≈4.5°, 425 RPM, 2.5 m/s | Same chain, 10 Dec 2024 |
| `raw/hotwire/MANIFEST.csv` | – | For each raw file: original archive path, original and published SHA-256 | – |
| `derived/performance_blades_0deg.csv` | derived | Cp and Ct against λ for the blades at 0°, 13 points | Sheet *Testexperiment* of the authors' workbook |
| `derived/energy_balance_battery_current.csv` | derived | Battery current against rotor speed, 200 to 650 RPM | Authors' sheet *Energy Balance* (Jan 2025) |
| `derived/hotwire_calibration_sheet_2024-12-10.csv` | derived | Mean voltage per calibration speed, as computed by the authors | Authors' sheet *Calibration hotwire day 3* |
| `processed/hotwire_calibration_points.csv` | processed | Mean voltage per calibration file | `scripts/process_hotwire.py` |
| `processed/hotwire_calibration_fit.csv` | processed | Refitted calibration coefficients next to the thesis values | `scripts/process_hotwire.py` |
| `processed/wake_profiles_pitched_blades.csv` | processed | Mean speed, standard deviation, TI = σ/U and σ/2.5 m/s at the 110 traverse points | `scripts/process_hotwire.py` |
| `digitised/performance_blades_4p5deg.csv` | digitised | Cp and Ct against λ for the blades at ≈4.5°, with error-bar ends | Thesis Figs. 5.1–5.3, `scripts/digitise_performance.py` |
| `transcribed/blade_geometry_table_a1.csv` | transcribed | Thesis Table A.1: radius, twist, chord, airfoil at 32 stations | Thesis p. 56 |

Column names carry their units where they have one (`_mps`, `_V`, `_A`, `_pct`). Other columns:

- `transcribed/blade_geometry_table_a1.csv`: `r` in m, `teta` (twist at 0° pitch) in degrees, `chord` in m, as the BEM solver expects.
- `processed/wake_profiles_pitched_blades.csv`: `u_std_mps` is the standard deviation of the 10,000 speed samples; `ti_local_pct` = 100·σ/U at the point; `ti_freestream_pct` = 100·σ/2.5 m/s, as in thesis Fig. 5.6.
- `digitised/performance_blades_4p5deg.csv`: `cp` is read from Fig. 5.1, `cp_fig5_2` is the same point read from Fig. 5.2 as a cross-check, and `*_errbar_low/high` are the ends of the error bars as drawn.
- `derived/energy_balance_battery_current.csv`: current in A as listed in the authors' sheet. The values at 575–650 RPM are negative; the sign convention is not recorded ([reproducibility.md](../docs/reproducibility.md), D8).

The BEM inputs and outputs are in [`../bem/`](../bem/README.md).

## Notes on individual datasets

**Raw hot-wire files.** FlexLogger stored the operator's university user name in the file metadata. Only the fields `User_Name` and `Test_properties~Operator` were removed. The voltage samples and all other properties are unchanged, and the samples were checked to be identical before and after. The files were renamed from their original names (for example `425,2DP,-15.tdms`). The mapping and both checksums are in `MANIFEST.csv`. The voltage channel is named `calibration3` in the calibration files and `hotwire` in the wake files.

**Lateral position.** `y` is the hot-wire position across the tunnel, in centimetres from the rotor axis. The sign convention is the one written in the original file names. The rotor disc spans ±30 cm.

**0° performance table.** The `lambda` column defines the positions plotted in thesis Fig. 5.2, and the digitisation confirms this (criterion V5b). The archived `RPM` column disagrees with `lambda` in rows 4 to 9 (λ = 4.40 to 5.97). It is kept as `rpm_as_archived`, next to the rotor speed implied by λ = ωR/V0 with R = 0.30 m (`rpm_implied_by_lambda`). The energy-balance sheet lists 325 and 575 RPM, which suggests the test grid may have differed from the plotted λ values. The archive does not settle this.

**Digitised 4.5° data.**

- **Recovery.** The raw thrust and controller-current exports for the ≈4.5° blades are not in the project archive, so these values were recovered from the thesis figures.
- **Validation.** The method was first checked on data that are archived and plotted in the same figures:
  - BEM curves: median error 0.0003–0.0005 in Cp and Ct (V5a);
  - 0° markers: maximum error 0.0004 in Cp (V5b).
- **λ values.** These are not digitised; each marker is assigned to the shared test grid.
- **Error bars.** The ends are digitised with the same method but cannot be validated, because no archived error values exist.
- **Thesis values.** The thesis gives no numerical table for these points.

**Not published.** The archive also contains these files, which are not used in the thesis figures and are not included:

- a second wake campaign (*Measurements day 1*, 10 Dec 2024, blade pitch not recorded);
- a later calibration (13 Dec 2024) and wind-intake measurements;
- the CSV exports of the TDMS files, which hold 1,000 decimated rows each.
