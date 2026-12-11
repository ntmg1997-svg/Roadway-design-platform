"""Core geometry and design-check engine for the roadway design platform.

Units: US customary throughout (feet, mph, percent grade) unless a name says otherwise.
"""

from .stationing import format_station, parse_station
from .geometry.horizontal import HorizontalAlignment, PI
from .geometry.vertical import VerticalAlignment, PVI
from .standards.loader import load_standard
from .checks.runner import DesignCriteria, run_checks

__all__ = [
    "format_station",
    "parse_station",
    "HorizontalAlignment",
    "PI",
    "VerticalAlignment",
    "PVI",
    "load_standard",
    "DesignCriteria",
    "run_checks",
]

__version__ = "0.1.0"
