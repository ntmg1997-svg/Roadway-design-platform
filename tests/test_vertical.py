import pytest

from roadway_engine.geometry.horizontal import GeometryError
from roadway_engine.geometry.vertical import PVI, VerticalAlignment


def profile():
    return VerticalAlignment([PVI(0, 100), PVI(1000, 130, 600), PVI(2000, 110)])


def test_grades_and_curve_data():
    v = profile()
    assert v.grades == pytest.approx([0.03, -0.02])
    c = v.curves[0]
    assert c.curve_type == "crest"
    assert c.a_percent == pytest.approx(5.0)
    assert c.k_value == pytest.approx(120.0)
    assert c.vpc_station == 700 and c.vpt_station == 1300
    assert c.vpc_elevation == pytest.approx(121.0)
    assert c.vpt_elevation == pytest.approx(124.0)


def test_elevations():
    v = profile()
    assert v.elevation_at(700) == pytest.approx(121.0)
    assert v.elevation_at(1300) == pytest.approx(124.0)
    # middle ordinate at PVI = A L / 800
    assert v.elevation_at(1000) == pytest.approx(130 - 5 * 600 / 800)
    assert v.elevation_at(500) == pytest.approx(115.0)
    assert v.grade_at(1000) == pytest.approx(0.005)


def test_high_point():
    c = profile().curves[0]
    sta, elev = c.turning_point
    assert sta == pytest.approx(700 + 0.03 * 600 / 0.05)
    assert elev == pytest.approx(c.elevation_at(sta))


def test_sag():
    v = VerticalAlignment([PVI(0, 100), PVI(1000, 80, 400), PVI(2000, 90)])
    c = v.curves[0]
    assert c.curve_type == "sag"
    assert c.turning_point[0] == pytest.approx(800 + 0.02 * 400 / 0.03)


def test_overlap_raises():
    with pytest.raises(GeometryError, match="overlap"):
        VerticalAlignment([PVI(0, 100), PVI(500, 110, 400), PVI(800, 100, 400), PVI(2000, 120)])
