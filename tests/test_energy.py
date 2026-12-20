"""V6 of docs/validation-protocol.md: energy-balance arithmetic of thesis §5.3.

Inputs as printed in the thesis: 300 RPM, I_q = 0.62 A, V_batt = 14.4 V,
I_batt = 0.13 A, K_t = 0.0334 Nm/A, R_motor = 5 ohm, P_T = 0.5 W.
"""
import pytest

from thesis_analysis import energy

B = energy.balance(rpm=300, iq=0.62, v_batt=14.4, i_batt=0.13)


def test_eq_4_2_datasheet_torque_constant():
    assert round(energy.kt_from_kv(255), 4) == 0.0374


def test_eq_5_7_torque():
    assert round(B.torque, 4) == 0.0207


def test_eq_5_8_angular_speed():
    assert round(B.omega, 2) == 31.42


def test_eq_5_9_mechanical_power():
    assert round(B.p_mech, 2) == 0.65


def test_eq_5_10_motor_copper_loss():
    assert round(B.p_motor, 3) == 1.922


def test_eq_5_13_right_hand_side():
    assert round(B.losses, 2) == 2.42


@pytest.mark.xfail(strict=True, reason=(
    "Eq. 5.13 prints 2.378 for P_batt + P_mech, which follows from P_batt = 1.728 W. "
    "With the 0.13 A stated in the text the sum is 2.522 W (docs/reproducibility.md, D3)."))
def test_eq_5_13_left_hand_side_with_stated_current():
    assert round(B.inflow, 3) == 2.378


@pytest.mark.xfail(strict=True, reason=(
    "Eq. 5.12 uses P_batt = 1.728 W, which equals 14.4 V x 0.12 A (the 300 RPM row of the "
    "archived battery-current sheet). With the 0.13 A stated in the text, P_batt = 1.872 W. "
    "Reported in docs/reproducibility.md; the thesis is not altered."))
def test_eq_5_12_battery_power_with_stated_current():
    assert round(B.p_batt, 3) == 1.728


def test_eq_5_12_value_matches_archived_battery_current_sheet():
    import pandas as pd
    from pathlib import Path

    sheet = pd.read_csv(Path(__file__).resolve().parents[1] / "data" / "derived"
                        / "energy_balance_battery_current.csv")
    i_batt = sheet.loc[sheet.rpm == 300, "battery_current_A"].item()
    assert round(14.4 * i_batt, 3) == 1.728
