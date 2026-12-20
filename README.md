# Wind Tunnel Investigation of Wake Structure and Rotor Performance of a Model Wind Turbine

**Bachelor's thesis · Technical University of Denmark (DTU) · 2024–2025**<br>
**Contribution to a research project funded by the Siemens Foundation**

[![tests](https://github.com/Aimanm99/Bachelor-Thesis-Interaction-of-wind-turbine-wakes/actions/workflows/tests.yml/badge.svg)](https://github.com/Aimanm99/Bachelor-Thesis-Interaction-of-wind-turbine-wakes/actions/workflows/tests.yml)

**Aiman Merzouk** and **Sergio Giannini** modelled, assembled and tested a three-bladed, 0.6 m model wind turbine at DTU:

- a Blade Element Momentum (BEM) model of the rotor, used to predict power and thrust and to study blade pitch;
- an instrumented nacelle from an earlier DTU project, with a new 3D-printed housing, used to measure power and thrust;
- hot-wire traverses of the wake, used to decide whether a second turbine could operate in this wind tunnel.

This repository contains the original solver, the raw wake measurements and the code that regenerates the thesis results from them. It also states which results can be regenerated and which cannot.

**Aiman Merzouk's part** (thesis contribution statement): the BEM model of the rotor, its set-up with the measured blade and the DTU airfoil polars, and the angle-of-attack and pitch study; jointly with Sergio Giannini, the electronics, calibrations, all wind-tunnel tests and the analysis.

<p align="center">
  <img src="results/figures/performance_cp_ct.png" width="820" alt="Power and thrust coefficient against tip-speed ratio: measured points for blades at about 4.5 degrees and at 0 degrees, and BEM predictions at +1 and −3 degrees pitch">
  <br>
  <sub>The ≈4.5° points are digitised from the thesis figures (†). Measured C_P above BEM while measured C_T stays below it is not physically consistent; the authors suspect the controller current estimate used for torque (§5.1.1).</sub>
</p>

| Result | Value | Source |
| --- | --- | --- |
| Peak power coefficient after re-pitching the blades to ≈4.5° | C_P = 0.342 at λ = 5.03 (0.233 with the blades at 0°); the conclusions give 0.33 and 0.27 ([D2](docs/reproducibility.md)) | Data behind thesis Figs. 5.1 and 5.2 (digitised † and archived); §6.1 |
| BEM prediction, +1° pitch | C_P = 0.329 at λ = 5.84 | Archived BEM output |
| Model against measurement | Similar peak level; the measured optimum lies at a lower tip-speed ratio (about one unit in the thesis; 0.8 and 0.6 in the data for the two blade sets) | §5.1.1 |
| Wake at four diameters | 0.57–0.88 m/s across the traverse, against 2.5 m/s free stream | Raw hot-wire data, recomputed |
| Feasibility of a second turbine in this tunnel | Not feasible in this configuration: the wake had not recovered at 4D, the furthest station measured; a wall stands about 6D downstream | §6.1 |

† Digitised from the thesis figure, because the raw exports are not archived. The method is validated on archived data plotted in the same figures, with a median error of 0.0005 or less ([data/README.md](data/README.md)).

---

## Overview

### Research context

The thesis is the students' academic contribution to the research project *Interaction of wind turbine wakes: a wind tunnel experimental investigation with four model wind turbines*. The project is funded by a **Siemens Foundation** grant of DKK 28,000 and hosted at DTU; according to the grant notification (not reproduced here), the recipients are Sergio Giannini, Aiman Merzouk and Fabio Pierella. The thesis itself does not mention the grant.

Before wakes can be studied with several turbines, one turbine must be well characterised: its power and thrust curves, how its wake develops, and whether the tunnel leaves room for a second rotor. That characterisation is the scope of the thesis. The multi-turbine experiments belong to the wider project and are not part of this work.

| | |
| --- | --- |
| **Authors** | Aiman Merzouk, Sergio Giannini |
| **Supervisors** | Fabio Pierella (Assistant Professor, DTU), Robert Flemming Mikkelsen (Senior Researcher, DTU) |
| **Period** | 23 September 2024 – 27 January 2025 · 20 ECTS |
| **Facility** | DTU Red Wind Tunnel, open test section 1.8 m × 1.65 m, V0 = 2.5 m/s |

<p align="center">
  <img src="docs/figures/wind-tunnel-setup.jpg" width="380" alt="The three-bladed model wind turbine on its tower in the open test section of the DTU Red Wind Tunnel, with the hot-wire probe on a stand downstream">
  &nbsp;
  <img src="docs/figures/turbine-components.jpg" width="420" alt="The disassembled model turbine laid out on a table: blades, hub, axle, brushless motor, Tinymovr controller board, CAN adapter, 3D-printed nacelle parts and battery">
  <br>
  <sub>Left: the turbine in the tunnel with the hot-wire probe downstream (thesis Fig. 4.15). Right: carbon-fibre blades, JD DC3515 motor, Tinymovr M5.2 controller, CANine adapter, 3D-printed nacelle and battery (Fig. 4.1).</sub>
</p>

### Engineering problem

- **Low Reynolds number.** The analysis uses SD7003 polars at Re = 40,000; estimated from the measured chord and rotor speed, the local section Reynolds number at the operating point is lower, about 20,000–30,000. In this range the airfoil's lift-to-drag ratio is very sensitive to Reynolds number and angle of attack.
- **Uncertain model input.** An earlier project on this turbine could not match its BEM model to measurements, partly because the modelled blade differed from the manufactured one.
- **Small signals, no torque sensor.** At 2.5 m/s the rotor produces about one watt or less. Torque had to be inferred from the motor controller's current estimate.
- **Confined facility.** The rotor disc covers about 10 % of the tunnel cross-section ([D7](docs/reproducibility.md)), and a wall stands about 6D downstream.

### Approach

```mermaid
flowchart LR
    G["Blade re-measured<br/>32 stations"] --> B["BEM model<br/>Cp, Ct, angle of attack"]
    P["DTU SD7003 polars<br/>Re 20k–100k"] --> B
    B --> S["Pitch study<br/>0° to +5°"]
    A["SD7003 optimum<br/>α ≈ 4–5°"] --> R["Blades re-pitched<br/>to ≈4.5°"]
    S --> V
    C["Calibrations<br/>Kt, load cell, hot-wire"] --> T["Rotor tests<br/>λ 2.5 to 8.2"]
    R --> T
    T --> V["Model vs<br/>measurement"]
    B --> V
    T --> W["Wake traverses<br/>1D to 4D"]
```

### Key decisions

The full problem → constraint → analysis → decision → outcome → limitation chains are in [docs/engineering-decisions.md](docs/engineering-decisions.md).

| Problem | Decision | Outcome |
| --- | --- | --- |
| Modelled blade did not match the real blade | Re-measured chord and twist every centimetre and verified them by 3D printing | Validated geometry used as model input |
| Best pitch unknown | Set the blades about 4.5° above the 0° reference, aiming at the SD7003 optimum angle of attack of 4–5°; the BEM pitch study put its own optimum at +1° | Measured C_P,max rose from 0.233 to 0.342 † (§6.1: 0.27 to 0.33) |
| No torque sensor | Calibrated the motor torque constant with falling masses | K_t = 0.0334 ± 0.0001 Nm/A, 11 % below the datasheet value |
| Load cell also measures tower drag | Measured with the blades removed and subtracted | Rotor-only thrust coefficient |
| High turbulence intensity behind the hub at 2D | Normalised by free-stream speed and inspected the time series | No root vortex; tip vortices identified at the blade-passing period instead |
| Room for a second turbine? | Traversed the wake to 4D | Wake not recovered; second turbine judged not feasible |

### Wake

<p align="center">
  <img src="results/figures/wake_profiles.png" width="820" alt="Mean speed and turbulence intensity across the tunnel at 1D, 2D, 3D and 4D downstream of the rotor">
</p>

The velocity deficit deepens up to 3D, where turbulence intensity peaks, and is nearly uniform but far below free-stream speed at 4D. The authors relate the slow recovery to the wake expanding beyond the limits of the tunnel after 2D and to blockage (§5.2.1). Speeds below 1 m/s, common from 2D onwards, are uncertain: the calibration has no points between 0 and 1 m/s, and a single wire cannot detect reversed flow ([reproducibility.md](docs/reproducibility.md#low-speed-limitation-of-the-wake-data)).

### Contributions

From the thesis contribution statement: *"Before the experimental phase, Sergio primarily focused on the 3D printing of the nacelle, while Aiman worked on developing the BEM model. Following this, we collaborated on the assembly and connection of the electronics and components. … All experiments were performed with both authors present."*

| | Responsibility |
| --- | --- |
| **Aiman Merzouk** | BEM model of the rotor: configuration with the measured blade and DTU polars, Cp and Ct predictions, angle-of-attack analysis, and the 0° to +5° pitch study (BEM optimum at +1°) |
| **Sergio Giannini** | Nacelle housing, produced by 3D printing |
| **Both authors** | Modifications to the BEM solver, electronics assembly, Tinymovr set-up, calibrations, all wind tunnel tests, data analysis, comparison with the model, reporting |
| **Supervisors' material** | BEM solver core by Fabio Pierella (© 2024 DTU Wind and Energy Systems); SD7003 polars measured by Robert F. Mikkelsen. Published here with the supervisors' permission. |

The processing package, the figure digitisation, the validation tests, the regenerated figures and these documents were added in December 2026, after the thesis, with AI assistance (see the note at the end). They are not part of the examined thesis.

---

## Reproducibility

Levels run from R0 (statement only) to R5 (regenerated from raw data or original inputs and checked in CI).

| Thesis result | Status | Level |
| --- | --- | --- |
| BEM curves in the thesis | Archived outputs published, but not regenerated: the configuration that produced them was not archived | R3 |
| Measured Cp, Ct at 0° / ≈4.5° | Archived derived table / digitised from figures; raw exports not archived | R2 / R1 |
| Tip-vortex count | 83 in the thesis; the stated rule gives 78 | R3 |
| Hot-wire calibration polynomial | Regenerated from 11 raw files; all four coefficients within 5·10⁻⁵ | R5 |
| Wake speed and turbulence profiles | Regenerated from 110 raw files | R5 |
| Tip-vortex samples (Table 5.1) | The four printed samples reproduced exactly from the raw record | R5 |
| BEM solver | Re-run of the last archived configuration equals its output to 10⁻¹⁶ | R5 |

Scale, evidence and the disagreements found between the thesis text and the archived files: [docs/reproducibility.md](docs/reproducibility.md). Acceptance criteria were committed before the checks were run: [docs/validation-protocol.md](docs/validation-protocol.md).

```bash
pip install -r requirements.txt && pip install --no-deps -e .
python scripts/process_hotwire.py        # raw TDMS -> data/processed/
python scripts/digitise_performance.py   # thesis figures -> data/digitised/
python scripts/make_figures.py           # -> results/figures/
pytest -m "not slow"                     # all checks except the BEM re-run
pytest -m slow                           # BEM re-run (~6 min)
```

## Repository structure

| Path | Contents |
| --- | --- |
| [`bem/`](bem/README.md) | Original BEM solver (unchanged), its inputs, archived outputs, and a driver script |
| [`data/`](data/README.md) | Raw hot-wire files, the authors' derived tables, processed, digitised and transcribed data; every file labelled by provenance |
| [`src/thesis_analysis/`](src/thesis_analysis) | Processing code: hot-wire calibration and wake statistics, figure digitisation, energy balance |
| [`scripts/`](scripts) | Entry points that regenerate `data/processed`, `data/digitised` and `results/figures` |
| [`tests/`](tests) | Automated checks V1–V7 of the validation protocol |
| [`results/figures/`](results/figures) | Figures regenerated from the data in this repository |
| [`docs/`](docs) | [Methodology](docs/methodology.md), [engineering decisions](docs/engineering-decisions.md), [reproducibility](docs/reproducibility.md), [validation protocol](docs/validation-protocol.md), and the thesis figures and photographs |

## Limitations

- Torque comes from the controller's current estimate, not a torque sensor. The authors note that measured C_P above BEM, with measured C_T below BEM, is not physically consistent (§5.1.1).
- One wind speed, pitch set by hand, and BEM and experiment compared at different nominal pitch values.
- Wake measured with a single-wire probe on one horizontal line, up to 4D. Below 1 m/s the hot-wire calibration has no intermediate points.
- The raw power and thrust exports are not archived. Their results are available only as derived or digitised values.

Future work proposed by the authors: more precise blade manufacturing and pitch control, rapid prototyping of 3D-printed blades, an automated hot-wire traverse, and small wind-farm layouts (§6.2).

## Authors, acknowledgements and citation

- **Authors:** Aiman Merzouk and Sergio Giannini, Technical University of Denmark.
- **Supervisors:** Fabio Pierella and Robert Flemming Mikkelsen, DTU Wind and Energy Systems.
- **Acknowledged in the thesis:** Benny, who introduced the authors to hot-wire anemometry; Max Hardwicke and Louis du Toit, whose earlier bachelor project produced the instrumented nacelle and who helped throughout; and the DTU Skylab staff, for access to their workshop.
- **Funding:** Siemens Foundation project grant to the research project. The grant does not imply employment by, or sponsorship from, Siemens.
- **Reference:** M. O. L. Hansen, *Aerodynamics of Wind Turbines*, Routledge, 2015.

To cite this work, see [CITATION.cff](CITATION.cff). The thesis, its figures and photographs, the measurement data and the BEM solver remain the work of their respective authors and of DTU. No open-source licence is granted for them in this repository.

*This repository was organised and documented in December 2026 with the help of Claude, an AI assistant by Anthropic. Claude helped with structure, code for data processing and checks, and writing. The research, model, experiments and results are the work of the thesis authors.*
