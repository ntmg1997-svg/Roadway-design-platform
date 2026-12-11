import math

import pytest

from roadway_engine.checks import formulas as F
from roadway_engine.standards.loader import load_standard

STD = load_standard("aashto_2018")
SPEEDS = list(range(15, 85, 5))


def test_ssd_equation_rounds_up_to_table():
    """Table 3-1 design SSD is the Eq. 3-2 value rounded up to the next 5 ft."""
    for v in SPEEDS:
        table = STD.lookup("stopping_sight_distance_ft", v).value
        calc = F.ssd_level(v)
        assert table == pytest.approx(5 * math.ceil(calc / 5 - 1e-9)), v


def test_crest_k_table_consistent_with_equation():
    for v in SPEEDS:
        s = STD.lookup("stopping_sight_distance_ft", v).value
        k = STD.lookup("crest_k_ssd", v).value
        assert k == math.ceil(F.k_crest_from_ssd(s)), v


def test_sag_k_table_consistent_with_equation():
    for v in SPEEDS:
        s = STD.lookup("stopping_sight_distance_ft", v).value
        k = STD.lookup("sag_k_ssd", v).value
        # Published K is the computed value rounded for design (usually up); within 1.
        assert abs(k - F.k_sag_from_ssd(s)) < 1.0, v


def test_crest_length_cases():
    # S < L case: L = A S^2 / 2158
    assert F.crest_length_required(425, 6) == pytest.approx(6 * 425**2 / 2158.0, rel=1e-3)
    # S > L case: L = 2S - 2158/A
    assert F.crest_length_required(425, 3.0) == pytest.approx(850 - 2158.0 / 3.0, rel=1e-3)
    # small A: sight distance is available on any length
    assert F.crest_length_required(425, 2.0) == 0.0
    # inverse
    for L, A in [(600, 2.09), (900, 6.0), (200, 1.0)]:
        s = F.crest_sight_distance(L, A)
        assert F.crest_length_required(s, A) == pytest.approx(L, rel=1e-6)


def test_sag_length_cases():
    assert F.sag_length_required(425, 6) == pytest.approx(6 * 425**2 / (400 + 3.5 * 425))
    assert F.sag_length_required(425, 1.0) == pytest.approx(max(850 - (400 + 3.5 * 425), 0))
    s = F.sag_sight_distance(400, 2.2)
    assert F.sag_length_required(s, 2.2) == pytest.approx(400, rel=1e-6)


def test_ssd_on_grade():
    assert F.ssd_on_grade(50, 0.0) == pytest.approx(1.47 * 50 * 2.5 + 2500 / (30 * 11.2 / 32.2))
    assert F.ssd_on_grade(50, -0.06) > F.ssd_on_grade(50, 0.0) > F.ssd_on_grade(50, 0.06)


def test_min_radius_matches_published_table_3_7():
    # Green Book Table 3-7 (emax 8%): 50 mph -> 758 ft, 60 mph -> 1200 ft, 70 mph -> 1810 ft
    # (published radii are rounded to about three significant figures)
    for v, r in [(50, 758), (60, 1200), (70, 1810)]:
        f = STD.lookup("side_friction_fmax", v).value
        assert F.min_radius(v, 0.08, f) == pytest.approx(r, rel=0.005), v


def test_hso():
    assert F.horizontal_sightline_offset(1000, 425) == pytest.approx(
        1000 * (1 - math.cos(math.radians(28.65 * 0.425))))
    # exact geometry: middle ordinate of a chord-length arc S on radius R
    assert F.horizontal_sightline_offset(1000, 425) == pytest.approx(
        1000 * (1 - math.cos(425 / 2000)), rel=5e-4)


# Independent benchmark: TxDOT Roadway Design Manual Table 4-7 (emax = 8%), which
# reproduces AASHTO Green Book Table 3-10b (Method 5). 50 mph: (e %, R ft).
TXDOT_EMAX8_50MPH = [
    (3.0, 3820), (4.0, 2720), (5.0, 2040), (6.0, 1560), (6.6, 1330), (7.0, 1190),
    (7.4, 1060), (7.8, 901), (8.0, 758),
]
# TxDOT RDM Table 4-6 (emax = 6%), 50 mph.
TXDOT_EMAX6_50MPH = [(3.0, 3480), (4.0, 2300), (5.0, 1510), (5.6, 1160), (6.0, 833)]


@pytest.mark.parametrize("emax,rows", [(0.08, TXDOT_EMAX8_50MPH), (0.06, TXDOT_EMAX6_50MPH)])
def test_method5_reproduces_published_superelevation_table(emax, rows):
    f = STD.lookup("side_friction_fmax", 50).value
    vr = STD.lookup("average_running_speed_mph", 50).value
    rmin = F.min_radius(50, emax, f)
    for e_pct, r in rows:
        r = max(r, rmin)  # the e = emax row is Rmin rounded to the nearest foot
        e, _ = F.superelevation_method5(r, 50, emax, f, vr)
        # Published radii are rounded, so allow 0.1 % of e
        assert e * 100 == pytest.approx(e_pct, abs=0.1), (e_pct, r)


def test_method5_properties():
    f = STD.lookup("side_friction_fmax", 60).value
    vr = STD.lookup("average_running_speed_mph", 60).value
    rmin = F.min_radius(60, 0.08, f)
    e_min_r, f_min_r = F.superelevation_method5(rmin, 60, 0.08, f, vr)
    assert e_min_r == pytest.approx(0.08)
    assert f_min_r == pytest.approx(f)
    prev = 0
    for r in [20000, 10000, 5000, 3000, 2000, 1500, rmin]:
        e, _ = F.superelevation_method5(r, 60, 0.08, f, vr)
        assert prev <= e <= 0.08 + 1e-12
        prev = e
    with pytest.raises(ValueError):
        F.superelevation_method5(rmin * 0.9, 60, 0.08, f, vr)


def test_spiral_limits():
    lo, hi = F.spiral_length_limits(1500, 50)
    assert lo == pytest.approx(math.sqrt(24 * 0.66 * 1500))
    assert hi == pytest.approx(math.sqrt(24 * 3.3 * 1500))


def test_runoff():
    lr, lt = F.superelevation_runoff(6.0, 0.50, 12, 1)
    assert lr == pytest.approx(144.0)
    assert lt == pytest.approx(48.0)


# TxDOT RDM Table 4-7 (emax = 8%), radii for e = 3, 5, 7 % at every design speed.
TXDOT_EMAX8_ALL = {
    3.0: [415, 730, 1070, 1480, 1960, 2510, 3130, 3820, 4580, 5420, 6140, 6930, 7780, 8700],
    5.0: [172, 314, 499, 727, 991, 1310, 1650, 2040, 2470, 2960, 3410, 3910, 4460, 5050],
    7.0: [70, 135, 231, 360, 518, 716, 933, 1190, 1480, 1820, 2180, 2580, 3010, 3480],
}
TXDOT_RMIN_EMAX8 = [38, 76, 134, 214, 314, 444, 587, 758, 960, 1200, 1480, 1810, 2210, 2670]


def test_method5_all_speeds_against_txdot_table_4_7():
    """Confirms fmax and the average running speeds used by Method 5 at every speed."""
    for i, v in enumerate(SPEEDS):
        f = STD.lookup("side_friction_fmax", v).value
        vr = STD.lookup("average_running_speed_mph", v).value
        assert F.min_radius(v, 0.08, f) == pytest.approx(TXDOT_RMIN_EMAX8[i], abs=max(1.0, 0.005 * TXDOT_RMIN_EMAX8[i])), v
        for e_pct, radii in TXDOT_EMAX8_ALL.items():
            e, _ = F.superelevation_method5(radii[i], v, 0.08, f, vr)
            assert e * 100 == pytest.approx(e_pct, abs=0.1), (v, e_pct)
