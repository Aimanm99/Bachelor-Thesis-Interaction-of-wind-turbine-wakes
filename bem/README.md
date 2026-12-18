# BEM model of the rotor

This folder holds the Blade Element Momentum solver used in the thesis, its inputs and its archived outputs. The files are taken unchanged from the project archive, and their SHA-256 checksums match the archived originals. The only new file is the driver [`run_bem_sweep.py`](run_bem_sweep.py), which calls the solver without changing it.

## Authorship

| Part | Author | Notes |
| --- | --- | --- |
| Solver core: classes `Airfoil`, `Blade`, `Rotor`, `BEM`, induction iteration, forces | Fabio Pierella, © 2024 DTU Wind and Energy Systems | Written as the supervisor's solution, following Hansen, *Aerodynamics of Wind Turbines*, ch. 6 |
| Modifications made during the thesis (see below) | Aiman Merzouk and Sergio Giannini | Made jointly by both authors |
| Application to the model rotor: geometry, polar, operating conditions, pitch study | Aiman Merzouk, per the thesis contribution statement | Run script adapted from a template by F. Pierella |

The supervisors gave permission for their code to be published in this repository. This repository does not grant a licence for it. Reuse beyond reading and reproducing the thesis needs the copyright holder's agreement.

## Files

| File | Origin | Changed? |
| --- | --- | --- |
| [`solver/bem.py`](solver/bem.py) | Solver as used in the thesis: the supervisor's solution with the authors' modifications | No (SHA-256 `9b755ae9…`) |
| [`reference/bem_supervisor_solution.py`](reference/bem_supervisor_solution.py) | The supervisor's solution before the modifications, kept so the modifications can be inspected with `diff` | No (`ee06c2ab…`) |
| [`inputs/blade_caliper_measured.csv`](inputs/blade_caliper_measured.csv) | Caliper-measured blade, 32 stations; identical in value to thesis Table A.1 | No (`33eca505…`) |
| [`inputs/sd7003_polar_dtu.csv`](inputs/sd7003_polar_dtu.csv) | SD7003 lift and drag measured at DTU by R. F. Mikkelsen, Re = 20,000, 30,000, 40,000, 50,000, 60,000 and 100,300 | No (`92ea8883…`) |
| [`outputs/thesis/`](outputs/thesis) | Archived BEM outputs for pitch −3° and 0° to +5° (columns `Lambda`, `Cp`, `Ct`, `Cq`). The +1° and −3° files are the BEM curves of thesis Figs. 5.1–5.3 (verified, V5a) | Renamed only |
| [`outputs/archived_last_run/`](outputs/archived_last_run) | Output of the last archived run of the run script (pitch −3°, R = 0.31 m) | Renamed only |
| [`run_bem_sweep.py`](run_bem_sweep.py) | Driver adapted from the archived run script | New; its header lists the differences |

Archived file names: `-3pitchangleBEM.csv`, `0pitchangleBEM.csv` … `5pitchangleBEM.csv`, `0pitchangle50KRBEM.csv` and `0pitch20KRBEM.csv` (folder `BEM pitchangles`), and `simulation_data.csv`.

### Modifications made during the thesis

Run `diff reference/bem_supervisor_solution.py solver/bem.py`. The changes are:

1. The lower Reynolds-number bound is set to 20,000 (`Re_min = 20.0e3`).
2. The angle of attack is clipped to the range 1° to 60° before the polar look-up.
3. A commented-out line fixes the local Reynolds number at 40,000. It is inactive in the archived file.
4. New post-processing methods: `plotAngleOfAttack`, `saveAngleOfAttackData`, `plotFlowAngle`, `saveFlowAngleData` and `plotClCd`. These produced the angle-of-attack analysis of thesis §3.3.1.

In the configurations tested here, changes 1 and 2 do not alter the results: the original and the modified solver give identical outputs.

### Solver settings

ρ = 1.20 kg/m³; ν = 1.5·10⁻⁵ m²/s; Glauert correction with a_c = 0.4; under-relaxation 0.5; convergence when the inductions change by less than 10⁻⁵, with at most 50 iterations. Cl and Cd are interpolated linearly in angle of attack and Reynolds number, and the local Reynolds number is capped to the polar range. The blade stations are shifted so that the outermost station lies at the rotor radius R.

## Running

```bash
pip install -e ".[bem]"
python bem/run_bem_sweep.py --out results/bem_rerun.csv                 # last archived configuration
python bem/run_bem_sweep.py --pitch 1 --radius 0.30 --out results/bem_pitch1.csv
```

A sweep of 30 tip-speed ratios takes about six minutes on one CPU core.

## What is reproduced, and what is not

| Check | Result |
| --- | --- |
| Re-run of the last archived configuration: pitch −3°, R = 0.31 m, measured blade, DTU polar (criterion V1) | **Reproduced**: max \|ΔCp\| = 1·10⁻¹⁶ against `simulation_data.csv` |
| Archived 0° output against the thesis text: Cp = 0.32 at λ = 6.04 (criterion V2) | **Consistent**: Cp,max = 0.3220 at λ = 6.038 |
| Regeneration of the archived thesis outputs in `outputs/thesis/` | **Not reproduced** |

The configuration that produced `outputs/thesis/` was not archived. Re-runs of the archived solver at 0° pitch give these peaks, against 0.3220 at λ = 6.038 in the archived output:

| Configuration | Cp,max | λ at peak |
| --- | --- | --- |
| R = 0.30 m, local Re capped to the polar range | 0.2942 | 6.234 |
| R = 0.31 m, local Re capped to the polar range | 0.2806 | 6.234 |
| R = 0.30 m, local Re fixed at 40,000 (commented line activated) | 0.3587 | 6.038 |
| R = 0.31 m, local Re fixed at 40,000 | 0.3386 | 6.038 |

The thesis states that the Reynolds number was "capped at 40000" (§3.2), but none of these configurations reproduces the archived output. The search was stopped at this point on purpose: trying further combinations until one matched would make the agreement meaningless. The archived outputs are therefore published as **outputs of the thesis**, not as results regenerated by this repository. What links them to the thesis is checked separately: the thesis figures were drawn from exactly these files. Digitised BEM curves of Figs. 5.1–5.3 agree with them to a median 0.0005 ([`docs/validation-protocol.md`](../docs/validation-protocol.md), V5a).

The two `variant` files (`0pitchangle50KR`, `0pitch20KR`) are 0° runs with Reynolds-number settings that the archive does not describe. They are not used in the thesis figures.
