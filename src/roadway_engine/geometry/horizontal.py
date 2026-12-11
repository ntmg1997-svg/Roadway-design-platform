"""Horizontal alignment built from points of intersection (PIs).

Conventions
-----------
* Coordinates are (x, y) = (easting, northing) in feet.
* Azimuths are radians clockwise from north (+y).
* Offsets are positive to the RIGHT of the alignment looking ahead on station.
* Curves use the arc definition (Lc = R * Delta). Degree of curve D = 5729.578 / R.
* Interior PIs may carry a circular curve radius and optional entry / exit clothoid
  spirals (Ls_in, Ls_out may differ). The first and last PIs are the POB and POE.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from ..stationing import format_station
from .spiral import SpiralData, spiral_xy

TWO_PI = 2.0 * math.pi


class GeometryError(ValueError):
    """Raised when the requested alignment cannot be built (e.g. overlapping curves)."""


def _dir(az: float) -> tuple[float, float]:
    return math.sin(az), math.cos(az)


def _right(az: float) -> tuple[float, float]:
    return math.cos(az), -math.sin(az)


def _norm_angle(a: float) -> float:
    """Normalize to (-pi, pi]."""
    a = math.fmod(a, TWO_PI)
    if a <= -math.pi:
        a += TWO_PI
    elif a > math.pi:
        a -= TWO_PI
    return a


def azimuth(p0: tuple[float, float], p1: tuple[float, float]) -> float:
    az = math.atan2(p1[0] - p0[0], p1[1] - p0[1])
    return az % TWO_PI


def format_bearing(az: float) -> str:
    """Quadrant bearing, e.g. N 45°30'00" E."""
    deg = math.degrees(az % TWO_PI)
    if deg <= 90:
        ns, ew, ang = "N", "E", deg
    elif deg <= 180:
        ns, ew, ang = "S", "E", 180 - deg
    elif deg <= 270:
        ns, ew, ang = "S", "W", deg - 180
    else:
        ns, ew, ang = "N", "W", 360 - deg
    return f"{ns} {format_dms(ang)} {ew}"


def format_dms(deg: float) -> str:
    total = round(abs(deg) * 3600, 0)
    d = int(total // 3600)
    m = int((total - d * 3600) // 60)
    s = total - d * 3600 - m * 60
    return f"{d}°{m:02d}'{s:02.0f}\""


@dataclass(frozen=True)
class PI:
    """Point of intersection. `radius` None (or 0) means an angle point with no curve."""

    x: float
    y: float
    radius: float | None = None
    ls_in: float = 0.0
    ls_out: float = 0.0
    name: str | None = None


@dataclass(frozen=True)
class AlignmentPoint:
    x: float
    y: float
    azimuth: float
    station: float


class Element:
    kind = "element"

    def __init__(self, start_station: float, length: float):
        self.start_station = start_station
        self.length = length

    @property
    def end_station(self) -> float:
        return self.start_station + self.length

    def point_at(self, s: float) -> tuple[float, float, float]:  # pragma: no cover - abstract
        raise NotImplementedError

    def curvature_at(self, s: float) -> float:
        """Signed curvature (1/ft), positive for right-hand (clockwise) curvature."""
        return 0.0


class Tangent(Element):
    kind = "tangent"

    def __init__(self, start_station, length, x0, y0, az):
        super().__init__(start_station, length)
        self.x0, self.y0, self.az = x0, y0, az

    def point_at(self, s):
        dx, dy = _dir(self.az)
        return self.x0 + s * dx, self.y0 + s * dy, self.az


class Arc(Element):
    kind = "arc"

    def __init__(self, start_station, length, cx, cy, radius, az0, side):
        super().__init__(start_station, length)
        self.cx, self.cy, self.radius, self.az0, self.side = cx, cy, radius, az0, side

    def point_at(self, s):
        az = self.az0 + self.side * s / self.radius
        rx, ry = _right(az)
        return (
            self.cx - self.side * self.radius * rx,
            self.cy - self.side * self.radius * ry,
            az % TWO_PI,
        )

    def curvature_at(self, s):
        return self.side / self.radius


class SpiralIn(Element):
    """Spiral from tangent (TS) to curve (SC)."""

    kind = "spiral_in"

    def __init__(self, start_station, length, x0, y0, az0, radius, side):
        super().__init__(start_station, length)
        self.x0, self.y0, self.az0, self.radius, self.side = x0, y0, az0, radius, side

    def point_at(self, s):
        lx, ly = spiral_xy(s, self.radius, self.length)
        dx, dy = _dir(self.az0)
        rx, ry = _right(self.az0)
        theta = s * s / (2 * self.radius * self.length)
        return (
            self.x0 + lx * dx + self.side * ly * rx,
            self.y0 + lx * dy + self.side * ly * ry,
            (self.az0 + self.side * theta) % TWO_PI,
        )

    def curvature_at(self, s):
        return self.side * s / (self.radius * self.length)


class SpiralOut(Element):
    """Spiral from curve (CS) to tangent (ST). Built backward from the ST."""

    kind = "spiral_out"

    def __init__(self, start_station, length, x_st, y_st, az_out, radius, side):
        super().__init__(start_station, length)
        self.x_st, self.y_st, self.az_out, self.radius, self.side = x_st, y_st, az_out, radius, side

    def point_at(self, s):
        l = self.length - s
        lx, ly = spiral_xy(l, self.radius, self.length)
        dx, dy = _dir(self.az_out)
        rx, ry = _right(self.az_out)
        theta = l * l / (2 * self.radius * self.length)
        return (
            self.x_st - lx * dx + self.side * ly * rx,
            self.y_st - lx * dy + self.side * ly * ry,
            (self.az_out - self.side * theta) % TWO_PI,
        )

    def curvature_at(self, s):
        return self.side * (self.length - s) / (self.radius * self.length)


@dataclass
class CurveData:
    """Tabulated curve data for one PI, as shown in a plan-sheet curve table."""

    pi_index: int
    name: str | None
    pi_x: float
    pi_y: float
    pi_station: float
    delta: float  # radians, absolute
    direction: str  # "R" or "L"
    radius: float
    degree_of_curve: float  # degrees, arc definition
    ls_in: float
    ls_out: float
    theta_s_in: float
    theta_s_out: float
    t_in: float
    t_out: float
    arc_length: float
    arc_delta: float
    total_length: float
    external: float
    middle_ordinate: float | None
    ts_station: float
    sc_station: float
    cs_station: float
    st_station: float
    spiral_in: SpiralData = field(repr=False, default=None)
    spiral_out: SpiralData = field(repr=False, default=None)

    @property
    def has_spirals(self) -> bool:
        return self.ls_in > 0 or self.ls_out > 0

    def to_dict(self) -> dict:
        d = {
            "pi": self.name or f"PI {self.pi_index}",
            "pi_station": format_station(self.pi_station),
            "delta": format_dms(math.degrees(self.delta)) + f" {self.direction}T",
            "radius_ft": round(self.radius, 2),
            "degree_of_curve": format_dms(self.degree_of_curve),
            "tangent_in_ft": round(self.t_in, 2),
            "tangent_out_ft": round(self.t_out, 2),
            "arc_length_ft": round(self.arc_length, 2),
            "total_length_ft": round(self.total_length, 2),
            "external_ft": round(self.external, 2),
        }
        if self.middle_ordinate is not None:
            d["middle_ordinate_ft"] = round(self.middle_ordinate, 2)
        if self.has_spirals:
            d.update(
                {
                    "ls_in_ft": self.ls_in,
                    "ls_out_ft": self.ls_out,
                    "theta_s_in": format_dms(math.degrees(self.theta_s_in)),
                    "theta_s_out": format_dms(math.degrees(self.theta_s_out)),
                    "ts": format_station(self.ts_station),
                    "sc": format_station(self.sc_station),
                    "cs": format_station(self.cs_station),
                    "st": format_station(self.st_station),
                }
            )
        else:
            d.update({"pc": format_station(self.ts_station), "pt": format_station(self.st_station)})
        return d


class HorizontalAlignment:
    """A stationed horizontal alignment computed from a PI list."""

    def __init__(self, pis: list[PI], start_station: float = 0.0, name: str = "CL"):
        if len(pis) < 2:
            raise GeometryError("An alignment needs at least two PIs (POB and POE).")
        self.pis = list(pis)
        self.start_station = float(start_station)
        self.name = name
        self.elements: list[Element] = []
        self.curves: list[CurveData] = []
        self._build()

    # ------------------------------------------------------------------ build
    def _build(self) -> None:
        pts = [(p.x, p.y) for p in self.pis]
        n = len(pts)
        az = [azimuth(pts[i], pts[i + 1]) for i in range(n - 1)]
        legs = [math.dist(pts[i], pts[i + 1]) for i in range(n - 1)]
        if any(L <= 0 for L in legs):
            raise GeometryError("Consecutive PIs must not coincide.")

        # Pass 1: curve geometry per interior PI (tangent lengths, spiral data).
        geo: list[dict | None] = [None] * n
        for i in range(1, n - 1):
            pi = self.pis[i]
            delta_signed = _norm_angle(az[i] - az[i - 1])
            if not pi.radius or abs(delta_signed) < 1e-12:
                if pi.ls_in or pi.ls_out:
                    raise GeometryError(f"PI {i}: spirals given without a radius.")
                geo[i] = {"t_in": 0.0, "t_out": 0.0, "delta": delta_signed, "angle_point": True}
                continue
            R = float(pi.radius)
            if R <= 0:
                raise GeometryError(f"PI {i}: radius must be positive.")
            delta = abs(delta_signed)
            if abs(delta - math.pi) < 1e-9:
                raise GeometryError(f"PI {i}: a 180 degree deflection cannot be curved.")
            s1 = SpiralData.compute(pi.ls_in, R)
            s2 = SpiralData.compute(pi.ls_out, R)
            arc_delta = delta - s1.theta_s - s2.theta_s
            if arc_delta < -1e-12:
                raise GeometryError(
                    f"PI {i}: spirals are too long for the deflection "
                    f"(theta_s in + out = {math.degrees(s1.theta_s + s2.theta_s):.3f} deg "
                    f"> delta = {math.degrees(delta):.3f} deg)."
                )
            sin_d, cos_d = math.sin(delta), math.cos(delta)
            t_in = s1.k + ((R + s2.p) - (R + s1.p) * cos_d) / sin_d
            t_out = s2.k + ((R + s1.p) - (R + s2.p) * cos_d) / sin_d
            geo[i] = {
                "t_in": t_in,
                "t_out": t_out,
                "delta": delta_signed,
                "R": R,
                "s1": s1,
                "s2": s2,
                "arc_delta": max(arc_delta, 0.0),
                "angle_point": False,
            }

        # Check tangent overlap on every leg.
        for i in range(n - 1):
            t_prev = geo[i]["t_out"] if geo[i] else 0.0
            t_next = geo[i + 1]["t_in"] if geo[i + 1] else 0.0
            if t_prev + t_next > legs[i] + 1e-6:
                raise GeometryError(
                    f"Curves overlap between PI {i} and PI {i + 1}: tangents need "
                    f"{t_prev + t_next:.2f} ft but the PIs are {legs[i]:.2f} ft apart."
                )

        # Pass 2: lay out elements with stationing.
        sta = self.start_station
        cur = pts[0]
        for i in range(n - 1):
            nxt = geo[i + 1]
            t_next = nxt["t_in"] if nxt else 0.0
            # Tangent from current point to the start of the next curve (or the POE).
            dx, dy = _dir(az[i])
            end = (pts[i + 1][0] - t_next * dx, pts[i + 1][1] - t_next * dy)
            tan_len = math.dist(cur, end)
            if tan_len > 1e-9:
                self.elements.append(Tangent(sta, tan_len, cur[0], cur[1], az[i]))
                sta += tan_len
            cur = end
            if i + 1 == n - 1 or nxt is None:
                continue
            if nxt["angle_point"]:
                continue
            cur, sta = self._add_curve(i + 1, nxt, az[i], az[i + 1], cur, sta)
        self.end_station = sta

    def _add_curve(self, idx, g, az_in, az_out, ts, sta):
        R, s1, s2 = g["R"], g["s1"], g["s2"]
        side = 1.0 if g["delta"] > 0 else -1.0
        pi = self.pis[idx]
        dx, dy = _dir(az_in)
        rx, ry = _right(az_in)
        cx = ts[0] + s1.k * dx + side * (R + s1.p) * rx
        cy = ts[1] + s1.k * dy + side * (R + s1.p) * ry
        dxo, dyo = _dir(az_out)
        st = (pi.x + g["t_out"] * dxo, pi.y + g["t_out"] * dyo)

        ts_sta = sta
        if s1.ls > 0:
            self.elements.append(SpiralIn(sta, s1.ls, ts[0], ts[1], az_in, R, side))
            sta += s1.ls
        sc_sta = sta
        arc_len = R * g["arc_delta"]
        if arc_len > 1e-9:
            self.elements.append(Arc(sta, arc_len, cx, cy, R, (az_in + side * s1.theta_s), side))
            sta += arc_len
        cs_sta = sta
        if s2.ls > 0:
            self.elements.append(SpiralOut(sta, s2.ls, st[0], st[1], az_out, R, side))
            sta += s2.ls
        st_sta = sta

        delta = abs(g["delta"])
        external = math.hypot(pi.x - cx, pi.y - cy) - R
        self.curves.append(
            CurveData(
                pi_index=idx,
                name=pi.name,
                pi_x=pi.x,
                pi_y=pi.y,
                pi_station=ts_sta + g["t_in"],
                delta=delta,
                direction="R" if side > 0 else "L",
                radius=R,
                degree_of_curve=math.degrees(100.0 / R),
                ls_in=s1.ls,
                ls_out=s2.ls,
                theta_s_in=s1.theta_s,
                theta_s_out=s2.theta_s,
                t_in=g["t_in"],
                t_out=g["t_out"],
                arc_length=arc_len,
                arc_delta=g["arc_delta"],
                total_length=st_sta - ts_sta,
                external=external,
                middle_ordinate=None if (s1.ls or s2.ls) else R * (1 - math.cos(delta / 2)),
                ts_station=ts_sta,
                sc_station=sc_sta,
                cs_station=cs_sta,
                st_station=st_sta,
                spiral_in=s1,
                spiral_out=s2,
            )
        )
        return st, sta

    # ------------------------------------------------------------- queries
    @property
    def length(self) -> float:
        return self.end_station - self.start_station

    def element_at(self, station: float) -> Element:
        if station < self.start_station - 1e-6 or station > self.end_station + 1e-6:
            raise ValueError(
                f"Station {format_station(station)} is outside the alignment "
                f"({format_station(self.start_station)} to {format_station(self.end_station)})."
            )
        for el in self.elements:
            if station <= el.end_station + 1e-9:
                return el
        return self.elements[-1]

    def point_at(self, station: float, offset: float = 0.0) -> AlignmentPoint:
        el = self.element_at(station)
        s = min(max(station - el.start_station, 0.0), el.length)
        x, y, az = el.point_at(s)
        if offset:
            rx, ry = _right(az)
            x, y = x + offset * rx, y + offset * ry
        return AlignmentPoint(x, y, az, station)

    def curvature_at(self, station: float) -> float:
        el = self.element_at(station)
        return el.curvature_at(min(max(station - el.start_station, 0.0), el.length))

    def station_offset(self, x: float, y: float) -> tuple[float, float]:
        """Return (station, offset) of the nearest perpendicular projection of (x, y)."""

        def f(sta):
            p = self.point_at(sta)
            dx, dy = _dir(p.azimuth)
            return (x - p.x) * dx + (y - p.y) * dy

        candidates = [self.start_station, self.end_station]
        for el in self.elements:
            steps = max(2, int(math.ceil(el.length / 5.0)))
            prev_s = el.start_station
            prev_f = f(prev_s)
            for k in range(1, steps + 1):
                s = el.start_station + el.length * k / steps
                fs = f(s)
                if prev_f == 0:
                    candidates.append(prev_s)
                elif prev_f * fs < 0:
                    lo, hi, flo = prev_s, s, prev_f
                    for _ in range(60):
                        mid = 0.5 * (lo + hi)
                        fm = f(mid)
                        if flo * fm <= 0:
                            hi = mid
                        else:
                            lo, flo = mid, fm
                    candidates.append(0.5 * (lo + hi))
                prev_s, prev_f = s, fs
        best = min(candidates, key=lambda s: math.hypot(x - self.point_at(s).x, y - self.point_at(s).y))
        p = self.point_at(best)
        rx, ry = _right(p.azimuth)
        return best, (x - p.x) * rx + (y - p.y) * ry

    def points(self, interval: float = 25.0) -> list[AlignmentPoint]:
        """Densified points along the alignment, always including element ends."""
        stations = {self.start_station, self.end_station}
        for el in self.elements:
            stations.add(el.start_station)
            stations.add(el.end_station)
        s = math.ceil(self.start_station / interval) * interval
        while s < self.end_station:
            stations.add(s)
            s += interval
        return [self.point_at(s) for s in sorted(stations)]

    def element_table(self) -> list[dict]:
        rows = []
        for el in self.elements:
            x0, y0, az0 = el.point_at(0)
            row = {
                "type": el.kind,
                "start": format_station(el.start_station),
                "end": format_station(el.end_station),
                "length_ft": round(el.length, 3),
                "start_xy": (round(x0, 3), round(y0, 3)),
            }
            if el.kind == "tangent":
                row["bearing"] = format_bearing(el.az)
            elif el.kind == "arc":
                row["radius_ft"] = el.radius
            else:
                row["radius_ft"] = el.radius
            rows.append(row)
        return rows
