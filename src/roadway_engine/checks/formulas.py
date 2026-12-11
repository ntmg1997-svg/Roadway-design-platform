"""Closed-form design equations (US customary), following the AASHTO Green Book.

Each function is pure so the check runner can show its inputs and output. Equation
references use Green Book numbering and must be confirmed against the edition in use.
"""

from __future__ import annotations

import math

G_FT_S2 = 32.2
MPH_TO_FPS = 1.467  # Green Book uses 1.47 in its printed equations


# --------------------------------------------------------------- sight distance
def ssd_level(v_mph: float, t_s: float = 2.5, a_ft_s2: float = 11.2) -> float:
    """SSD = 1.47 V t + 1.075 V^2 / a   (Green Book Eq. 3-2)."""
    return 1.47 * v_mph * t_s + 1.075 * v_mph**2 / a_ft_s2


def ssd_on_grade(v_mph: float, grade: float, t_s: float = 2.5, a_ft_s2: float = 11.2) -> float:
    """SSD = 1.47 V t + V^2 / (30 (a/32.2 + G))   (Green Book Eq. 3-3). grade is decimal, + upgrade."""
    denom = 30.0 * (a_ft_s2 / G_FT_S2 + grade)
    if denom <= 0:
        raise ValueError("Downgrade too steep for the braking equation.")
    return 1.47 * v_mph * t_s + v_mph**2 / denom


def _crest_constant(h1: float, h2: float) -> float:
    """200 (sqrt h1 + sqrt h2)^2 = 2158 for h1 = 3.5 ft, h2 = 2.0 ft."""
    return 200.0 * (math.sqrt(h1) + math.sqrt(h2)) ** 2


def crest_length_required(s_ft: float, a_pct: float, h1: float = 3.5, h2: float = 2.0) -> float:
    """Minimum crest curve length for sight distance S (Green Book Eqs. 3-41 / 3-42).

    S < L:  L = A S^2 / (200 (sqrt h1 + sqrt h2)^2)
    S > L:  L = 2 S - 200 (sqrt h1 + sqrt h2)^2 / A
    """
    if a_pct <= 0:
        return 0.0
    c = _crest_constant(h1, h2)
    l_long = a_pct * s_ft**2 / c
    if l_long >= s_ft:
        return l_long
    return max(2.0 * s_ft - c / a_pct, 0.0)


def crest_sight_distance(l_ft: float, a_pct: float, h1: float = 3.5, h2: float = 2.0) -> float:
    """Sight distance available on a crest curve of length L (inverse of the above)."""
    if a_pct <= 0:
        return math.inf
    c = _crest_constant(h1, h2)
    s = math.sqrt(l_ft * c / a_pct) if l_ft > 0 else 0.0
    if l_ft > 0 and s <= l_ft:
        return s
    return (l_ft + c / a_pct) / 2.0


def sag_length_required(
    s_ft: float, a_pct: float, h_ft: float = 2.0, beta_deg: float = 1.0
) -> float:
    """Minimum sag curve length for headlight sight distance (Green Book Eqs. 3-49 / 3-50).

    S < L:  L = A S^2 / (200 (h + S tan b))        -> A S^2 / (400 + 3.5 S) with h=2, b=1 deg
    S > L:  L = 2 S - 200 (h + S tan b) / A        -> 2S - (400 + 3.5 S) / A
    The Green Book rounds 200 tan(1 deg) = 3.49 up to 3.5; this function uses 3.5 when
    beta is 1 degree so results match the published equations.
    """
    if a_pct <= 0:
        return 0.0
    tan_coeff = 3.5 if abs(beta_deg - 1.0) < 1e-12 else 200.0 * math.tan(math.radians(beta_deg))
    denom = 200.0 * h_ft + tan_coeff * s_ft
    l_long = a_pct * s_ft**2 / denom
    if l_long >= s_ft:
        return l_long
    return max(2.0 * s_ft - denom / a_pct, 0.0)


def sag_sight_distance(l_ft: float, a_pct: float, h_ft: float = 2.0, beta_deg: float = 1.0) -> float:
    """Headlight sight distance available on a sag of length L (numeric inverse)."""
    if a_pct <= 0:
        return math.inf
    lo, hi = 0.0, 1.0
    while sag_length_required(hi, a_pct, h_ft, beta_deg) < l_ft:
        hi *= 2.0
        if hi > 1e6:
            return math.inf
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if sag_length_required(mid, a_pct, h_ft, beta_deg) < l_ft:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def k_crest_from_ssd(s_ft: float, h1: float = 3.5, h2: float = 2.0) -> float:
    """K = S^2 / 2158 (S < L case), the basis of Green Book Table 3-34."""
    return s_ft**2 / _crest_constant(h1, h2)


def k_sag_from_ssd(s_ft: float) -> float:
    """K = S^2 / (400 + 3.5 S) (S < L case), the basis of Green Book Table 3-36."""
    return s_ft**2 / (400.0 + 3.5 * s_ft)


def horizontal_sightline_offset(radius_ft: float, s_ft: float) -> float:
    """HSO = R [1 - cos(28.65 S / R)]   (Green Book Eq. 3-37), angle in degrees.

    R is the radius to the centre of the inside lane; valid while S <= curve length.
    """
    return radius_ft * (1.0 - math.cos(math.radians(28.65 * s_ft / radius_ft)))


# -------------------------------------------------------- curves & superelevation
def min_radius(v_mph: float, emax: float, fmax: float) -> float:
    """Rmin = V^2 / (15 (0.01 emax% + fmax)) = V^2 / (15 (e + f))   (Green Book Eq. 3-10)."""
    return v_mph**2 / (15.0 * (emax + fmax))


def superelevation_method5(
    radius_ft: float, v_mph: float, emax: float, fmax: float, vr_mph: float
) -> tuple[float, float]:
    """Design superelevation e (decimal) and side friction f by AASHTO Method 5.

    Method 5 (Green Book Section 3.3.5) distributes side friction along an unsymmetrical
    parabola in curvature (1/R) between the Method 1 and Method 4 lines:

      1/R_PI  = 15 emax / VR^2           (e = emax just balances the running speed)
      1/R_max = 15 (emax + fmax) / V^2   (minimum radius)
      h       = emax (V^2 / VR^2) - emax (friction demand at design speed at the PI)
      tan s1  = h / (1/R_PI)
      tan s2  = (fmax - h) / (1/R_max - 1/R_PI)
      MO      = (1/R_PI)(1/R_max - 1/R_PI)(tan s2 - tan s1) / (2 / R_max)
      f(x)    = MO (x / x_PI)^2 + x tan s1                                  x <= x_PI
      f(x)    = MO ((x_max - x)/(x_max - x_PI))^2 + h + (x - x_PI) tan s2   x >  x_PI
      e       = V^2 x / 15 - f
    where x = 1/R. Returns (e, f). Raises if R < Rmin.
    """
    x = 1.0 / radius_ft
    x_pi = 15.0 * emax / vr_mph**2
    x_max = 15.0 * (emax + fmax) / v_mph**2
    if x > x_max * (1 + 1e-9):
        raise ValueError(f"Radius {radius_ft:.1f} ft is below Rmin {1 / x_max:.1f} ft.")
    if x_pi >= x_max:
        # Running speed balances emax only beyond Rmin: no curvature in friction distribution.
        x_pi = x_max
    h = emax * v_mph**2 / vr_mph**2 - emax
    tan1 = h / x_pi
    tan2 = (fmax - h) / (x_max - x_pi) if x_max > x_pi else 0.0
    mo = x_pi * (x_max - x_pi) * (tan2 - tan1) / (2.0 * x_max)
    if x <= x_pi:
        f = mo * (x / x_pi) ** 2 + x * tan1
    else:
        f = mo * ((x_max - x) / (x_max - x_pi)) ** 2 + h + (x - x_pi) * tan2
    e = v_mph**2 * x / 15.0 - f
    return e, f


def spiral_length_limits(
    radius_ft: float, v_mph: float, p_min: float = 0.66, p_max: float = 3.3, c: float = 4.0
) -> tuple[float, float]:
    """(Ls_min, Ls_max) per Green Book Eqs. 3-28, 3-29 and 3-30.

    Ls_min = max( sqrt(24 p_min R), 3.15 V^3 / (R C) ),   Ls_max = sqrt(24 p_max R)
    """
    ls_min = max(math.sqrt(24.0 * p_min * radius_ft), 3.15 * v_mph**3 / (radius_ft * c))
    ls_max = math.sqrt(24.0 * p_max * radius_ft)
    return ls_min, ls_max


def superelevation_runoff(
    e_pct: float, max_rel_gradient_pct: float, lane_width_ft: float = 12.0,
    lanes_rotated: float = 1.0, normal_crown_pct: float = 2.0,
) -> tuple[float, float]:
    """(Lr, Lt) per Green Book Eqs. 3-23 and 3-24.

    Lr = (w n1) ed bw / delta,   Lt = (eNC / ed) Lr,
    bw = [1 + 0.5 (n1 - 1)] / n1 for the number of lanes rotated (1 -> 1.00, 1.5 -> 0.83,
    2 -> 0.75, 2.5 -> 0.70, 3 -> 0.67, 3.5 -> 0.64); the same values appear in TxDOT RDM
    Table 4-9 (multilane adjustment factor).
    """
    bw_table = {1.0: 1.0, 1.5: 0.83, 2.0: 0.75, 2.5: 0.70, 3.0: 0.67, 3.5: 0.64}
    bw = bw_table.get(float(lanes_rotated))
    if bw is None:
        raise ValueError(f"No bw adjustment factor for {lanes_rotated} lanes rotated.")
    lr = lane_width_ft * lanes_rotated * e_pct * bw / max_rel_gradient_pct
    lt = normal_crown_pct / e_pct * lr if e_pct > 0 else 0.0
    return lr, lt
