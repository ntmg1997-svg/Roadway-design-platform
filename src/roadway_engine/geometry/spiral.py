"""Clothoid (Euler) spiral math.

A clothoid's curvature varies linearly with length: k(l) = l / (R * Ls), so the
tangent deflection at length l is theta(l) = l^2 / (2 R Ls). Local coordinates are
measured from the TS (or ST) with x along the tangent and y toward the curve centre.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


def spiral_xy(length: float, radius: float, total_length: float) -> tuple[float, float]:
    """Local (x, y) of the point `length` along a clothoid that reaches `radius` at `total_length`.

    Uses the Fresnel power series, accurate to better than 1e-9 relative for theta < 1.2 rad,
    which covers any practical highway spiral (theta_s rarely exceeds 0.3 rad).
    """
    if length <= 0:
        return 0.0, 0.0
    theta = length * length / (2.0 * radius * total_length)
    # x = l * sum((-1)^n theta^(2n) / ((4n+1)(2n)!)), y = l * sum((-1)^n theta^(2n+1) / ((4n+3)(2n+1)!))
    x_sum = 0.0
    y_sum = 0.0
    for n in range(10):
        x_sum += (-1) ** n * theta ** (2 * n) / ((4 * n + 1) * math.factorial(2 * n))
        y_sum += (-1) ** n * theta ** (2 * n + 1) / ((4 * n + 3) * math.factorial(2 * n + 1))
    return length * x_sum, length * y_sum


@dataclass(frozen=True)
class SpiralData:
    """Standard spiral elements for a spiral of length Ls joining a tangent to radius R."""

    ls: float
    radius: float
    theta_s: float  # spiral angle, radians
    xs: float  # tangent distance TS->SC along the tangent
    ys: float  # offset at SC
    p: float  # shift of the circular arc from the tangent
    k: float  # abscissa of the shifted PC from the TS
    lt: float  # long tangent
    st: float  # short tangent
    lc: float  # spiral long chord

    @classmethod
    def compute(cls, ls: float, radius: float) -> "SpiralData":
        if ls <= 0:
            return cls(0.0, radius, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        theta_s = ls / (2.0 * radius)
        xs, ys = spiral_xy(ls, radius, ls)
        p = ys - radius * (1.0 - math.cos(theta_s))
        k = xs - radius * math.sin(theta_s)
        lt = xs - ys / math.tan(theta_s)
        st = ys / math.sin(theta_s)
        lc = math.hypot(xs, ys)
        return cls(ls, radius, theta_s, xs, ys, p, k, lt, st, lc)
