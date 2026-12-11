"""Vertical alignment (profile) built from PVIs with symmetric parabolic vertical curves.

Grades are stored as decimals (0.02 = 2%) and reported in percent. A is the algebraic
difference in grade in percent and K = L / A (ft per percent of A), as in the AASHTO
Green Book.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..stationing import format_station
from .horizontal import GeometryError


@dataclass(frozen=True)
class PVI:
    station: float
    elevation: float
    length: float = 0.0  # vertical curve length; 0 = grade break with no curve
    name: str | None = None


@dataclass
class VerticalCurve:
    pvi_index: int
    name: str | None
    pvi_station: float
    pvi_elevation: float
    length: float
    g1: float  # decimal
    g2: float  # decimal

    @property
    def vpc_station(self) -> float:
        return self.pvi_station - self.length / 2

    @property
    def vpt_station(self) -> float:
        return self.pvi_station + self.length / 2

    @property
    def vpc_elevation(self) -> float:
        return self.pvi_elevation - self.g1 * self.length / 2

    @property
    def vpt_elevation(self) -> float:
        return self.pvi_elevation + self.g2 * self.length / 2

    @property
    def a_percent(self) -> float:
        """Algebraic difference in grades, percent (absolute value)."""
        return abs(self.g2 - self.g1) * 100.0

    @property
    def k_value(self) -> float | None:
        return self.length / self.a_percent if self.a_percent > 0 else None

    @property
    def curve_type(self) -> str:
        if self.g2 < self.g1:
            return "crest"
        if self.g2 > self.g1:
            return "sag"
        return "none"

    @property
    def rate_of_change(self) -> float:
        """r = (g2 - g1) / L, per ft (decimal grade per ft)."""
        return (self.g2 - self.g1) / self.length if self.length else 0.0

    def elevation_at(self, station: float) -> float:
        x = station - self.vpc_station
        return self.vpc_elevation + self.g1 * x + (self.g2 - self.g1) / (2 * self.length) * x * x

    def grade_at(self, station: float) -> float:
        x = station - self.vpc_station
        return self.g1 + (self.g2 - self.g1) * x / self.length

    @property
    def turning_point(self) -> tuple[float, float] | None:
        """(station, elevation) of the high point (crest) or low point (sag), if on the curve."""
        if self.length <= 0 or self.g1 == self.g2:
            return None
        x = -self.g1 * self.length / (self.g2 - self.g1)
        if 0 <= x <= self.length:
            sta = self.vpc_station + x
            return sta, self.elevation_at(sta)
        return None

    def to_dict(self) -> dict:
        d = {
            "pvi": self.name or f"PVI {self.pvi_index}",
            "pvi_station": format_station(self.pvi_station),
            "pvi_elevation_ft": round(self.pvi_elevation, 3),
            "type": self.curve_type,
            "length_ft": self.length,
            "g1_percent": round(self.g1 * 100, 4),
            "g2_percent": round(self.g2 * 100, 4),
            "a_percent": round(self.a_percent, 4),
            "k": round(self.k_value, 2) if self.k_value else None,
            "vpc": format_station(self.vpc_station),
            "vpc_elevation_ft": round(self.vpc_elevation, 3),
            "vpt": format_station(self.vpt_station),
            "vpt_elevation_ft": round(self.vpt_elevation, 3),
        }
        tp = self.turning_point
        if tp:
            key = "high_point" if self.curve_type == "crest" else "low_point"
            d[key] = {"station": format_station(tp[0]), "elevation_ft": round(tp[1], 3)}
        return d


class VerticalAlignment:
    def __init__(self, pvis: list[PVI], name: str = "PGL"):
        if len(pvis) < 2:
            raise GeometryError("A profile needs at least two PVIs.")
        self.pvis = sorted(pvis, key=lambda p: p.station)
        self.name = name
        self.grades: list[float] = []
        self.curves: list[VerticalCurve] = []
        self._build()

    def _build(self) -> None:
        p = self.pvis
        for i in range(len(p) - 1):
            run = p[i + 1].station - p[i].station
            if run <= 0:
                raise GeometryError("PVI stations must be strictly increasing.")
            self.grades.append((p[i + 1].elevation - p[i].elevation) / run)
        if p[0].length or p[-1].length:
            raise GeometryError("The first and last PVIs cannot carry vertical curves.")
        for i in range(1, len(p) - 1):
            if p[i].length < 0:
                raise GeometryError(f"PVI {i}: curve length must be non-negative.")
            if p[i].length > 0:
                self.curves.append(
                    VerticalCurve(i, p[i].name, p[i].station, p[i].elevation, p[i].length,
                                  self.grades[i - 1], self.grades[i])
                )
        # Overlap and extent checks.
        for c in self.curves:
            if c.vpc_station < p[0].station - 1e-6 or c.vpt_station > p[-1].station + 1e-6:
                raise GeometryError(f"PVI {c.pvi_index}: vertical curve extends past the profile ends.")
        for a, b in zip(self.curves, self.curves[1:]):
            if a.vpt_station > b.vpc_station + 1e-6:
                raise GeometryError(
                    f"Vertical curves at PVI {a.pvi_index} and PVI {b.pvi_index} overlap "
                    f"(VPT {format_station(a.vpt_station)} > VPC {format_station(b.vpc_station)})."
                )

    @property
    def start_station(self) -> float:
        return self.pvis[0].station

    @property
    def end_station(self) -> float:
        return self.pvis[-1].station

    def _check(self, station: float) -> None:
        if station < self.start_station - 1e-6 or station > self.end_station + 1e-6:
            raise ValueError(f"Station {format_station(station)} is outside the profile.")

    def curve_at(self, station: float) -> VerticalCurve | None:
        for c in self.curves:
            if c.vpc_station <= station <= c.vpt_station:
                return c
        return None

    def _tangent_segment(self, station: float) -> int:
        for i in range(len(self.pvis) - 1):
            if station <= self.pvis[i + 1].station:
                return i
        return len(self.pvis) - 2

    def elevation_at(self, station: float) -> float:
        self._check(station)
        c = self.curve_at(station)
        if c:
            return c.elevation_at(station)
        i = self._tangent_segment(station)
        return self.pvis[i].elevation + self.grades[i] * (station - self.pvis[i].station)

    def grade_at(self, station: float) -> float:
        self._check(station)
        c = self.curve_at(station)
        if c:
            return c.grade_at(station)
        return self.grades[self._tangent_segment(station)]

    def grade_table(self) -> list[dict]:
        return [
            {
                "from": format_station(self.pvis[i].station),
                "to": format_station(self.pvis[i + 1].station),
                "grade_percent": round(g * 100, 4),
            }
            for i, g in enumerate(self.grades)
        ]
