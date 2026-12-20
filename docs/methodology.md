# Methodology

A short guide to how the thesis measurements and model runs were made, written for a reader who wants to judge the results without first reading the full thesis. Section numbers (§) refer to *Wind Tunnel Investigation of Wake Structure and Rotor Performance of a Model Wind Turbine* (Giannini & Merzouk, DTU, January 2025). This page describes the thesis. What this repository recomputes, and how closely, is in [reproducibility.md](reproducibility.md).

1. [Test object](#1-test-object)
2. [Instrumentation](#2-instrumentation)
3. [Calibrations](#3-calibrations)
4. [Wind-tunnel procedures](#4-wind-tunnel-procedures)
5. [BEM model](#5-bem-model)
6. [How the comparison was set up](#6-how-the-comparison-was-set-up)
7. [Wake analysis](#7-wake-analysis)
8. [Points to keep in mind](#8-points-to-keep-in-mind)

## 1. Test object

The model turbine continues an earlier DTU bachelor project by Hardwicke and du Toit (thesis ref. [6]), which designed the instrumented nacelle (§1, §4.1).

- Three carbon-fibre blades with the SD7003 airfoil, rotor radius 0.30 m. The geometry was re-measured with a caliper at 32 stations (§3.1, Table A.1); the values are in [`data/transcribed/blade_geometry_table_a1.csv`](../data/transcribed/blade_geometry_table_a1.csv).
- A JD DC3515 brushless motor acts as generator and brake. It is driven by a Tinymovr M5.2 controller (1024 encoder ticks per revolution) over a CANine CAN adapter, with a 12 V battery as source and sink (§4.1.1, Fig. 4.1).

## 2. Instrumentation

| Quantity | Sensor and acquisition (§) |
| --- | --- |
| Rotor thrust | Strain-gauge load cell under the tower, read through a Hottinger B.M. Scout 55 amplifier (§4.2.1) |
| Shaft torque | Not measured directly: τ = Kt · Iq, from the current estimate Iq reported by the Tinymovr (§5.1.1, eq. 5.7) |
| Rotor speed | Set in the Tinymovr GUI and checked with a digital tachometer (§4.3.1) |
| Flow speed in the wake | Dantec 55P11 single-wire hot-wire probe, NI cDAQ-9171 with NI-9215, NI FlexLogger, 10 s at 1 kHz per position (§4.2.2) |
| Reference speed | Pitot tube and FCO560 micromanometer (§4.2.3) |

The tests ran in the open test section (1.8 m × 1.65 m) of the DTU Red Wind Tunnel, at a free-stream speed of 2.5 m/s (§4.2.5).

## 3. Calibrations

All calibrations are in §4.2.4.

- **Motor torque constant.** Masses of 90–295 g hung from a 27.5 mm spool on the motor axle give a known torque. Fitting torque against the controller current gives Kt = 0.0334 ± 0.0001 N m/A ([Fig. 4.8](figures/fig4-8-motor-calibration.png)).
- **Load cell.** Known masses over a pulley give the factor Tc = 15.201, used after zeroing the sensor ([Fig. 4.10](figures/fig4-10-load-cell-calibration.png)).
- **Blade pitch.** The height difference between leading and trailing edge was measured along the blade. The pitched blade set came out at 4.5°, 4.6° and 4.7°.
- **Hot-wire.** Pitot-referenced speeds from 0 to 3 m/s, with air density from the laboratory temperature (21.5 °C) and pressure (102,350 Pa). The voltage-to-speed curve is a fourth-order polynomial with no constant term ([Fig. 4.14](figures/fig4-14-hot-wire-calibration.png)). The raw calibration records of 10 December 2024 are in [`data/raw/hotwire/`](../data/raw/hotwire/), and refitting them gives the same coefficients (check V3).

## 4. Wind-tunnel procedures

The two procedures are listed step by step in §4.3.1.

**Performance.** The load cell sits 0.5 m from the tunnel outlet. Tower and nacelle drag is measured first without blades and subtracted. With the blades on, the rotor speed is stepped through a range of tip-speed ratios. At each step the thrust voltage and the current estimate are exported once the controller has settled. Power is τ·ω, and Cp and Ct follow from the rotor area and the free-stream speed.

**Wake.** The turbine runs at its best operating point (425 RPM, λ ≈ 5.3). The hot-wire is mounted at hub height and moved across the tunnel in 5 cm steps at 1D, 2D, 3D and 4D downstream. A wall about 6D behind the turbine sets the furthest station (§4.2.5).

## 5. BEM model

The rotor was modelled with a blade element momentum solver written by the supervisor, Fabio Pierella (§3.2). Its documentation refers to Hansen, *Aerodynamics of Wind Turbines*, chapter 6. In the thesis the solver was set up and run for this rotor; both authors made the changes to it. The solver, its inputs, the archived outputs and the list of changes are in [`bem/`](../bem/README.md).

The model inputs are the measured blade geometry and the SD7003 polars measured at DTU, which span Re ≈ 20,000–100,000. It is run at V0 = 2.5 m/s for λ from 2.5 to 8.2 and for blade pitch from −3° to +5°. For each blade element the solver iterates the axial and tangential induction factors with Prandtl's tip-loss factor and Glauert's correction, then integrates the loads into thrust, torque, Cp and Ct (§2.3, §3.2). The thesis states the usual BEM assumptions: steady, uniform inflow, independent annuli and two-dimensional airfoil data (§2.3.5).

The model outputs used in the thesis are shown in [Fig. 3.1](figures/fig3-1-blade-chord-twist.png) (geometry), [Fig. 3.4](figures/fig3-4-angle-of-attack.png) (angle of attack), [Fig. 3.6](figures/fig3-6-bem-cp-pitch.png) (Cp) and [Fig. 3.7](figures/fig3-7-bem-ct-pitch.png) (Ct).

## 6. How the comparison was set up

**Pitch pairing.** Experiment and model are compared at different pitch settings, so each value must be read with its pitch. Two optima appear in the thesis:

- In the model, the mean angle of attack on the outer blade was 4.66° at 0° pitch and 4.56° at +1°, closer to the 4.5° optimum of the SD7003 at Re ≈ 40,000. The BEM Cp peak is highest at +1° (§3.3.1).
- On the turbine, the blades were re-pitched about 4.5° above their 0° reference, aiming at the airfoil's optimum angle of attack of 4–5° (§4.2.4).

The thesis treats each as the optimum of its own set-up and pairs runs at the same offset from it (§5.1.1, p. 40):

- the pitched blades (≈ 4.5°) with BEM at +1° ([Fig. 5.1](figures/fig5-1-cp-experiment-vs-bem.png), [Fig. 5.3](figures/fig5-3-ct-experiment-vs-bem.png));
- the 0° blades with BEM at −3°, 4° below the BEM optimum ([Fig. 5.2](figures/fig5-2-cp-pitch-comparison.png)).

The thesis does not explain why the two optima differ, for example through a difference between the physical pitch reference and the twist datum of the model. The comparison should therefore be read for trend, peak level and shift.

| Case | Pitch | Peak Cp | λ at peak | Where the number comes from |
| --- | --- | --- | --- | --- |
| BEM | 0° | 0.322 | 6.04 | archived solver output |
| BEM | +1° | 0.329 | 5.84 | archived solver output |
| BEM | −3° | 0.237 | 6.23 | archived solver output |
| Experiment | ≈ 4.5° | 0.342 | 5.03 | digitised from Fig. 5.1 (validated, see [data/README.md](../data/README.md)) |
| Experiment | 0° | 0.233 | 5.65 | authors' derived table |

The peak thrust coefficients are 0.675 at λ = 5.03 for the experiment (digitised) and 0.730 for BEM at +1°. The thesis conclusions round the peak Cp values differently (0.34, 0.27, 0.33). This difference is listed as D2 in [reproducibility.md](reproducibility.md).

**What the authors conclude** (§5.1.1, §6.1). The measured curves follow the BEM trend with a similar peak. They are flatter and peak at a lower λ: about one unit lower according to the thesis, and 0.8 (≈ 4.5° blades) and 0.6 (0° blades) lower in the data. The authors attribute this to:

- Reynolds-number effects;
- deviations in blade manufacture;
- three-dimensional flow;
- non-uniform inflow.

They also point out that measured Cp slightly above BEM, together with measured Ct below BEM, is not physically consistent. They suspect that the Tinymovr current estimate overstates the current, and with it the torque.

## 7. Wake analysis

Results are in §5.2. They come from the 10 December 2024 traverses with the pitched blades at 425 RPM.

- **Mean velocity.** The deficit deepens from 1D to 3D, with a clear shear layer at the rotor edge at 1D and 2D. Behind the hub at 1D the speed is locally higher, which the authors attribute to the nacelle shape. At 4D the profile is nearly flat but still well below the free stream ([Fig. 5.4](figures/fig5-4-wake-velocity-profiles.png)).
- **Turbulence intensity.** TI is the standard deviation divided by the mean speed (eq. 5.1). It is lowest at 1D, peaks at 3D and evens out at 4D ([Fig. 5.5](figures/fig5-5-wake-turbulence-intensity.png)).
- **Tip vortices.** In the 10 s record at 1D, 35 cm from the axis, the thesis counts samples beyond two standard deviations that are more than 0.04 s apart. It reports 83 vortices, against about 212 blade passages expected at 425 RPM. Detected vortices are 0.048 s apart, close to the 0.047 s blade-passing period. The authors explain the missed vortices by slight bowing of the blades, which puts the tips at different positions (§5.2.2).

The repository recomputes these profiles from the raw records ([`data/processed/`](../data/processed/), [`results/figures/wake_profiles.png`](../results/figures/wake_profiles.png)). The vortex count is discussed as D5 in [reproducibility.md](reproducibility.md).

## 8. Points to keep in mind

- **Torque is estimated, not measured.** Measured Cp depends on the controller's current estimate and is best read as indicative.
- **The facility constrains the wake.** The rotor blocks about a tenth of the tunnel cross-section (D7 in [reproducibility.md](reproducibility.md)). The test section is open and a wall stands about 6D downstream. The authors concluded that a second turbine could not be tested in this set-up (§6.1).
- **One operating condition.** All results are at 2.5 m/s. The wake was measured along one horizontal line per station with a single-wire probe.
- **Model and experiment differ in pitch.** The comparison is therefore about trend, peak level and shift, not point-by-point agreement.
