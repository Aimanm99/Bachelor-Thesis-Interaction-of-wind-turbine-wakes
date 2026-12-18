# Engineering decisions

The main decisions of the thesis, each traced from problem to outcome. Every entry is taken from the thesis; section numbers are given in brackets. Values marked † are digitised from the thesis figures ([data/README.md](../data/README.md)).

## 1. Blade geometry for the model

| | |
| --- | --- |
| **Problem** | An earlier project on the same turbine could not match its BEM predictions to its measurements. The blade geometry used in that model was suspected (§3.1). |
| **Constraint** | No drawings of the manufactured carbon-fibre blades existed, and the BEM is only as good as its chord and twist input. |
| **Analysis** | The given geometry was loaded into QBlade and 3D-printed, and the print did not match the real blade. |
| **Decision** | The blade was re-measured every centimetre: leading-edge and trailing-edge heights and chord. Twist was derived trigonometrically, and the result was checked by 3D-printing it again. |
| **Outcome** | The re-printed blade matched the experimental blade. The 32-station geometry (Table A.1, [`bem/inputs/`](../bem/inputs/blade_caliper_measured.csv)) became the model input. |
| **Limitation** | Manual caliper measurement. Twist near the tip varies irregularly (for example 0° at r = 0.27 m and 0.85° at r = 0.28 m), which points to measurement scatter or blade imperfections. |

## 2. Blade pitch

| | |
| --- | --- |
| **Problem** | The blades have no pitch indicator, and their best operating pitch was unknown (§4.2.4). |
| **Constraint** | Pitch had to be set by hand on a small blade. Steps below one degree are hard to set reliably. |
| **Analysis** | The SD7003 lift-to-drag ratio peaks near 4.5° angle of attack at Re ≈ 40,000 (Fig. 2.3). BEM gave a mean angle of attack on the outer blade of 4.66° at 0° pitch and 4.56° at +1°. A sweep from 0° to 5° showed the predicted Cp,max falling for pitch above +1° (§3.3). |
| **Decision** | A second blade set was calibrated about 4.5° above the 0° reference, by computing a target edge-height difference at each station. The result was 4.5°, 4.6° and 4.7° for the three blades. |
| **Outcome** | Measured Cp,max rose from 0.233 (blades at 0°) to 0.342† (≈4.5°). Both sets peaked about one unit of λ below their BEM counterparts (§5.1.1). |
| **Limitation** | The three blades differ by 0.2°, and the experiment was compared with BEM runs at different nominal pitch values, 4° apart, as chosen by the authors. |

## 3. Measuring rotor torque without a torque sensor

| | |
| --- | --- |
| **Problem** | Rotor power needs shaft torque, and the nacelle has no torque transducer (§4.1.1). |
| **Constraint** | The only torque-related signal is the motor controller's current estimate I_q. |
| **Analysis** | The datasheet K_v = 255 RPM/V gives K_t = 0.0374 Nm/A (eq. 4.2). A datasheet value may differ from the specific motor. |
| **Decision** | K_t was calibrated directly. Masses of 90 to 295 g were hung on a 27.5 mm spool while the motor braked at 200 RPM, and only readings taken after 2 s, once the controller had settled, were used. |
| **Outcome** | K_t = 0.0334 ± 0.0001 Nm/A, 11 % below the datasheet value. It was used for all torque values. |
| **Limitation** | I_q is an internal estimate of the controller. The authors note that measured Cp above BEM, with measured Ct below BEM, is not physically consistent and points to I_q overestimating the current (§5.1.1). |

## 4. Rotor thrust

| | |
| --- | --- |
| **Problem** | The load cell under the tower measures the drag of the tower and nacelle together with the rotor thrust (§4.2.1). |
| **Constraint** | One load cell, a small force at 2.5 m/s. |
| **Analysis** | The calibration with known masses was linear, with an offset that the amplifier's zeroing function removes. The slope is T_c = 15.201 (§4.2.4). |
| **Decision** | The thrust was measured with the blades removed at the test speed and subtracted from every measurement (§4.3.1, §5.1.1). |
| **Outcome** | Rotor-only C_T. With blades at ≈4.5° its maximum is 0.675† at λ = 5.03, against a BEM maximum of 0.73 near λ = 6. |
| **Limitation** | The blades-off measurement assumes that the drag of the tower and nacelle does not change when the rotor is running. |

## 5. Hot-wire calibration range

| | |
| --- | --- |
| **Problem** | The single-wire probe drifts with ambient conditions, and the wake speeds of interest are low (§4.2.4). |
| **Constraint** | A small calibration tunnel with pitot and micromanometer reference, usable from 0 to 3 m/s. |
| **Decision** | The probe was recalibrated at the start of every measurement session, using a fourth-order polynomial without a constant term. |
| **Outcome** | The 10 Dec 2024 calibration is reproduced from the raw files, with every coefficient within 5·10⁻⁵ ([reproducibility.md](reproducibility.md)). |
| **Limitation** | The calibration has no point between 0 and 1 m/s, and much of the wake at 2D to 4D is in that range. |

## 6. Wake survey and the question of a second turbine

| | |
| --- | --- |
| **Problem** | The funded project concerns wake interaction. The thesis had to establish whether a second turbine could operate in the wake of the first in this tunnel (§1, §6.1). |
| **Constraint** | Open test section of 1.8 m × 1.65 m, rotor disc about 10 % of the cross-section (thesis: above 10 %; 9.5 % for R = 0.30 m), and a wall about 6D downstream. One probe, traversed by hand (§4.2.5, §5.2.1). |
| **Decision** | The wake was traversed in 5 cm steps at 1D, 2D, 3D and 4D, at the optimum operating point (425 RPM, λ ≈ 5.3), sampling at 1 kHz for 10 s per point. |
| **Outcome** | At 4D the mean speed is 0.57–0.88 m/s across the whole traverse, against 2.5 m/s free stream. The wake fills the measured width and has not recovered. The authors judged a second turbine in this configuration not feasible (§6.1). |
| **Limitation** | Single horizontal line and single wire, no data beyond 4D, and confinement effects specific to this facility. |

## 7. Root vortex or measurement artefact

| | |
| --- | --- |
| **Problem** | Turbulence intensity near the hub at 2D is very high, which could indicate a root vortex (§5.2.1). |
| **Analysis** | TI = σ/U becomes large when U is small. Normalising σ by the free-stream speed (Fig. 5.6) removes that effect, and the time series at 2D, 5 cm shows no periodic content (Fig. 5.7). |
| **Decision** | The high TI was not interpreted as a root vortex. |
| **Outcome** | Tip vortices were identified instead at 1D, 35 cm, from Z-score outliers spaced 0.048 s apart, against a blade-passing period of 0.047 s at 425 RPM (§5.2.2). |
| **Limitation** | The vortex count depends on the grouping rule; see [reproducibility.md](reproducibility.md), D5. |

## 8. Energy balance of the drive train

| | |
| --- | --- |
| **Problem** | The controller uses regenerative braking: does the turbine deliver net power to the battery (§5.3)? |
| **Analysis** | Power balance P_batt + P_mech = I_q²·R + P_board at 300 RPM, with R = 5 Ω and P_board = 0.5 W. |
| **Outcome** | The losses in the motor winding and on the board (about 2.4 W) exceed the mechanical input (0.65 W). Power is always drawn from the battery, and there is no net regeneration. |
| **Limitation** | One input differs from the archived sheet (D3 in [reproducibility.md](reproducibility.md)); the conclusion is unaffected. The authors relate the losses to the winding resistance of the motor (§6.1). |
