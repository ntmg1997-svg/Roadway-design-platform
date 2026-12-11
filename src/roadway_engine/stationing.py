"""Station formatting and parsing (US customary, 100-ft stations)."""

from __future__ import annotations

import re

_STATION_RE = re.compile(r"^\s*(-?)(\d+)\+(\d+(?:\.\d*)?)\s*$")


def format_station(value: float, decimals: int = 2) -> str:
    """Format a distance in feet as a station string, e.g. 1234.5 -> '12+34.50'."""
    sign = "-" if value < 0 else ""
    v = round(abs(value), decimals)
    hundreds = int(v // 100)
    rest = v - hundreds * 100
    width = 3 + decimals if decimals else 2
    return f"{sign}{hundreds}+{rest:0{width}.{decimals}f}"


def parse_station(text: str | float | int) -> float:
    """Parse '12+34.50' (or a plain number) into feet."""
    if isinstance(text, (int, float)):
        return float(text)
    m = _STATION_RE.match(text)
    if not m:
        try:
            return float(text)
        except ValueError as exc:
            raise ValueError(f"Not a station: {text!r}") from exc
    sign, hundreds, rest = m.groups()
    if float(rest) >= 100:
        raise ValueError(f"Station remainder must be < 100: {text!r}")
    v = int(hundreds) * 100 + float(rest)
    return -v if sign else v
