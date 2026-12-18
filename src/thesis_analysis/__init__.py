"""Processing code for the thesis measurements.

Modules:
    hotwire   -- hot-wire calibration fit, wake mean speed and turbulence intensity
    digitise  -- recovery of plotted data points from the thesis figures
    energy    -- drive-train energy balance arithmetic

The BEM solver is not part of this package. It is kept unchanged in ``bem/``.
"""

#: Rotor radius used for tip-speed ratios of the experiments [m]
ROTOR_RADIUS = 0.30
#: Wind tunnel speed for all tests [m/s]
WIND_SPEED = 2.5


def tip_speed_ratio(rpm, radius=ROTOR_RADIUS, v0=WIND_SPEED):
    """lambda = omega R / V0 with omega = 2 pi RPM / 60 (eq. 2.19)."""
    import math

    return 2.0 * math.pi * rpm / 60.0 * radius / v0
