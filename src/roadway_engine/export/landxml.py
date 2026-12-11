"""LandXML 1.2 export of horizontal and vertical alignments.

LandXML 1.2 is the exchange format OpenRoads Designer imports natively for civil
geometry (File > Import > LandXML), so alignments built here can be rebuilt as ORD
civil geometry. Points are written "northing easting" per the LandXML schema.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from xml.etree import ElementTree as ET

from ..geometry.horizontal import Arc, HorizontalAlignment, SpiralIn, SpiralOut, Tangent, _dir
from ..geometry.vertical import VerticalAlignment

NS = "http://www.landxml.org/schema/LandXML-1.2"


def _pt(tag: str, parent: ET.Element, x: float, y: float) -> ET.Element:
    el = ET.SubElement(parent, tag)
    el.text = f"{y:.6f} {x:.6f}"
    return el


def _line_intersection(p, az1, q, az2):
    d1, d2 = _dir(az1), _dir(az2)
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12:
        return p
    t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den
    return p[0] + t * d1[0], p[1] + t * d1[1]


def _coord_geom(h: HorizontalAlignment, parent: ET.Element) -> None:
    cg = ET.SubElement(parent, "CoordGeom")
    for el in h.elements:
        x0, y0, az0 = el.point_at(0.0)
        x1, y1, az1 = el.point_at(el.length)
        if isinstance(el, Tangent):
            node = ET.SubElement(cg, "Line", length=f"{el.length:.6f}", staStart=f"{el.start_station:.6f}")
            _pt("Start", node, x0, y0)
            _pt("End", node, x1, y1)
        elif isinstance(el, Arc):
            rot = "cw" if el.side > 0 else "ccw"
            delta = el.length / el.radius
            node = ET.SubElement(cg, "Curve", rot=rot, crvType="arc", length=f"{el.length:.6f}",
                                 radius=f"{el.radius:.6f}", staStart=f"{el.start_station:.6f}",
                                 delta=f"{math.degrees(delta):.8f}")
            _pt("Start", node, x0, y0)
            _pt("Center", node, el.cx, el.cy)
            _pt("End", node, x1, y1)
            pi = _line_intersection((x0, y0), az0, (x1, y1), az1)
            _pt("PI", node, *pi)
        elif isinstance(el, (SpiralIn, SpiralOut)):
            rot = "cw" if el.side > 0 else "ccw"
            r_start, r_end = ("INF", f"{el.radius:.6f}") if isinstance(el, SpiralIn) else (f"{el.radius:.6f}", "INF")
            theta = el.length / (2 * el.radius)
            node = ET.SubElement(cg, "Spiral", length=f"{el.length:.6f}", radiusStart=r_start, radiusEnd=r_end,
                                 rot=rot, spiType="clothoid", staStart=f"{el.start_station:.6f}",
                                 theta=f"{math.degrees(theta):.8f}")
            _pt("Start", node, x0, y0)
            _pt("PI", node, *_line_intersection((x0, y0), az0, (x1, y1), az1))
            _pt("End", node, x1, y1)


def _profile(v: VerticalAlignment, parent: ET.Element) -> None:
    prof = ET.SubElement(parent, "Profile", name=v.name)
    pa = ET.SubElement(prof, "ProfAlign", name=v.name)
    for i, p in enumerate(v.pvis):
        if 0 < i < len(v.pvis) - 1 and p.length > 0:
            el = ET.SubElement(pa, "ParaCurve", length=f"{p.length:.6f}")
        else:
            el = ET.SubElement(pa, "PVI")
        el.text = f"{p.station:.6f} {p.elevation:.6f}"


def to_landxml(
    horizontal: HorizontalAlignment,
    vertical: VerticalAlignment | None = None,
    linear_unit: str = "USSurveyFoot",
    project_name: str = "roadway_engine",
) -> str:
    """Return a LandXML 1.2 document string. linear_unit: "USSurveyFoot" or "foot"."""
    now = datetime.now(timezone.utc)
    root = ET.Element("LandXML", xmlns=NS, version="1.2", date=now.strftime("%Y-%m-%d"),
                      time=now.strftime("%H:%M:%S"))
    units = ET.SubElement(root, "Units")
    ET.SubElement(units, "Imperial", areaUnit="squareFoot", linearUnit=linear_unit, volumeUnit="cubicYard",
                  temperatureUnit="fahrenheit", pressureUnit="inchHG", angularUnit="decimal degrees",
                  directionUnit="decimal degrees")
    ET.SubElement(root, "Project", name=project_name)
    ET.SubElement(root, "Application", name="roadway_engine", manufacturer="roadway-design-platform",
                  version="0.1.0")
    aligns = ET.SubElement(root, "Alignments", name=project_name)
    al = ET.SubElement(aligns, "Alignment", name=horizontal.name, length=f"{horizontal.length:.6f}",
                       staStart=f"{horizontal.start_station:.6f}")
    _coord_geom(horizontal, al)
    if vertical is not None:
        _profile(vertical, al)
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode")
