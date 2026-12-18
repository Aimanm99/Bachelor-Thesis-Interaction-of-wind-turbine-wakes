"""Energy balance of the nacelle drive train (thesis §5.3, eqs. 5.2–5.13).

    P_batt + P_mech = P_M + P_T
    P_batt = V_batt * I_batt,  P_mech = K_t * I_q * omega,
    P_M = I_q^2 * R_motor,     P_T = 0.5 W (Tinymovr board)
"""
from __future__ import annotations

import math
from dataclasses import dataclass

KT_MEASURED = 0.0334  # Nm/A, motor calibration (§4.2.4)
R_MOTOR = 5.0  # ohm, value used in the thesis (§5.3)
P_TINYMOVR = 0.5  # W, controller dissipation (§5.3)


def kt_from_kv(kv_rpm_per_volt: float) -> float:
    """Torque constant from the speed constant, K_t = 60 / (2 pi K_v) (eq. 4.1)."""
    return 60.0 / (2.0 * math.pi * kv_rpm_per_volt)


@dataclass(frozen=True)
class Balance:
    rpm: float
    omega: float
    torque: float
    p_batt: float
    p_mech: float
    p_motor: float
    p_board: float

    @property
    def inflow(self) -> float:
        return self.p_batt + self.p_mech

    @property
    def losses(self) -> float:
        return self.p_motor + self.p_board


def balance(rpm: float, iq: float, v_batt: float, i_batt: float,
            kt: float = KT_MEASURED, r_motor: float = R_MOTOR,
            p_board: float = P_TINYMOVR) -> Balance:
    omega = 2.0 * math.pi * rpm / 60.0
    torque = kt * iq
    return Balance(
        rpm=rpm,
        omega=omega,
        torque=torque,
        p_batt=v_batt * i_batt,
        p_mech=torque * omega,
        p_motor=iq**2 * r_motor,
        p_board=p_board,
    )
