import math

import pytest

from roadway_engine.geometry.horizontal import PI, GeometryError, HorizontalAlignment
from roadway_engine.geometry.spiral import SpiralData, spiral_xy


def _continuity(h, tol=1e-6):
    for a, b in zip(h.elements, h.elements[1:]):
        xa, ya, aza = a.point_at(a.length)
        xb, yb, azb = b.point_at(0.0)
        assert math.hypot(xa - xb, ya - yb) < tol, (a.kind, b.kind)
        assert abs(math.remainder(aza - azb, 2 * math.pi)) < 1e-9
        assert a.end_station == pytest.approx(b.start_station)


def simple_curve(R=1000.0, delta_deg=40.0):
    d = math.radians(delta_deg)
    # back tangent due east, ahead tangent turned right (clockwise) by delta
    return HorizontalAlignment(
        [PI(0, 0), PI(2000, 0, radius=R), PI(2000 + 2000 * math.cos(-d), 2000 * math.sin(-d))]
    )


def test_simple_curve_elements():
    R, D = 1000.0, 40.0
    h = simple_curve(R, D)
    c = h.curves[0]
    d = math.radians(D)
    assert c.direction == "R"
    assert c.delta == pytest.approx(d)
    assert c.t_in == pytest.approx(R * math.tan(d / 2))
    assert c.arc_length == pytest.approx(R * d)
    assert c.external == pytest.approx(R * (1 / math.cos(d / 2) - 1))
    assert c.middle_ordinate == pytest.approx(R * (1 - math.cos(d / 2)))
    assert c.degree_of_curve == pytest.approx(5729.578 / R, rel=1e-6)
    assert c.ts_station == pytest.approx(2000 - c.t_in)
    assert c.pi_station == pytest.approx(2000)
    assert h.length == pytest.approx(2000 - 2 * c.t_in + 2000 + c.arc_length)
    _continuity(h)


def test_pt_on_ahead_tangent():
    h = simple_curve()
    c = h.curves[0]
    p = h.point_at(c.st_station)
    d = math.radians(40)
    assert p.x == pytest.approx(2000 + c.t_out * math.cos(-d))
    assert p.y == pytest.approx(c.t_out * math.sin(-d))


def test_left_curve_and_offset_sign():
    h = HorizontalAlignment([PI(0, 0), PI(0, 1000, radius=500), PI(-1000, 1000)])
    assert h.curves[0].direction == "L"
    p = h.point_at(100, offset=10)  # heading north, right is east
    assert p.x == pytest.approx(10)
    assert p.y == pytest.approx(100)


def test_spiral_series_matches_numeric_integration():
    R, Ls = 800.0, 300.0
    n = 20000
    x = y = 0.0
    for i in range(n):
        l = (i + 0.5) * Ls / n
        th = l * l / (2 * R * Ls)
        x += math.cos(th) * Ls / n
        y += math.sin(th) * Ls / n
    sx, sy = spiral_xy(Ls, R, Ls)
    assert sx == pytest.approx(x, abs=1e-6)
    assert sy == pytest.approx(y, abs=1e-6)


def test_spiral_data_approximations():
    s = SpiralData.compute(200.0, 1500.0)
    assert s.theta_s == pytest.approx(200 / 3000)
    assert s.p == pytest.approx(200**2 / (24 * 1500), rel=1e-3)
    assert s.k == pytest.approx(100.0, rel=1e-3)


def test_spiral_curve_geometry():
    R, Ls, D = 1500.0, 175.0, 40.0
    d = math.radians(D)
    h = HorizontalAlignment(
        [PI(0, 0), PI(3000, 0, radius=R, ls_in=Ls, ls_out=Ls), PI(3000 + 3000 * math.cos(d), 3000 * math.sin(d))]
    )
    c = h.curves[0]
    s = c.spiral_in
    assert c.direction == "L"
    assert c.t_in == pytest.approx((R + s.p) * math.tan(d / 2) + s.k)
    assert c.arc_delta == pytest.approx(d - 2 * s.theta_s)
    assert c.total_length == pytest.approx(2 * Ls + R * (d - 2 * s.theta_s))
    assert c.external == pytest.approx((R + s.p) / math.cos(d / 2) - R)
    _continuity(h)
    # ST lies on the ahead tangent at distance T from the PI
    p = h.point_at(c.st_station)
    assert p.x == pytest.approx(3000 + c.t_out * math.cos(d))
    assert p.y == pytest.approx(c.t_out * math.sin(d))
    # curvature ramps linearly 0 -> 1/R -> 0
    assert h.curvature_at(c.ts_station + Ls / 2) == pytest.approx(-0.5 / R)
    assert h.curvature_at((c.sc_station + c.cs_station) / 2) == pytest.approx(-1 / R)


def test_asymmetric_spirals_continuous():
    h = HorizontalAlignment(
        [PI(0, 0), PI(3000, 0, radius=1200, ls_in=150, ls_out=250), PI(5000, -1500)]
    )
    c = h.curves[0]
    assert c.t_in != pytest.approx(c.t_out)
    _continuity(h)
    p = h.point_at(c.st_station)
    az = math.atan2(-1500, 2000)
    assert p.x == pytest.approx(3000 + c.t_out * math.cos(az))
    assert p.y == pytest.approx(c.t_out * math.sin(az))


def test_station_offset_roundtrip():
    h = HorizontalAlignment(
        [PI(0, 0), PI(1500, 600, radius=1200), PI(2800, 300, radius=1500, ls_in=175, ls_out=175),
         PI(4500, 1200)]
    )
    for sta in [100, 900, 1500, 2300, 2600, 3500]:
        for off in [-25.0, 0.0, 40.0]:
            p = h.point_at(sta, off)
            s2, o2 = h.station_offset(p.x, p.y)
            assert s2 == pytest.approx(sta, abs=1e-5)
            assert o2 == pytest.approx(off, abs=1e-5)


def test_overlap_raises():
    with pytest.raises(GeometryError, match="overlap"):
        HorizontalAlignment([PI(0, 0), PI(500, 0, radius=5000), PI(500, 500)])


def test_spirals_too_long_raises():
    with pytest.raises(GeometryError, match="too long"):
        HorizontalAlignment([PI(0, 0), PI(3000, 0, radius=500, ls_in=400, ls_out=400), PI(6000, 200)])


def test_angle_point_without_curve():
    h = HorizontalAlignment([PI(0, 0), PI(1000, 0), PI(2000, 100)])
    assert h.curves == []
    assert h.length == pytest.approx(1000 + math.hypot(1000, 100))


def test_start_station():
    h = HorizontalAlignment([PI(0, 0), PI(1000, 0)], start_station=1000)
    assert h.end_station == pytest.approx(2000)
    with pytest.raises(ValueError):
        h.point_at(500)
