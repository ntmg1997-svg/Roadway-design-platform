"""Project file (YAML) loading: alignments plus design criteria in one document."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from .checks.runner import DesignCriteria, Report, run_checks
from .geometry.horizontal import PI, HorizontalAlignment
from .geometry.vertical import PVI, VerticalAlignment
from .stationing import parse_station
from .standards.loader import load_standard


@dataclass
class Project:
    name: str
    criteria: DesignCriteria
    horizontal: HorizontalAlignment | None
    vertical: VerticalAlignment | None
    standards_dirs: list[str]

    def run(self) -> Report:
        std = load_standard(self.criteria.standard, self.standards_dirs)
        return run_checks(self.criteria, self.horizontal, self.vertical, std)


def project_from_dict(doc: dict, base_dir: Path | None = None) -> Project:
    crit = dict(doc["criteria"])
    criteria = DesignCriteria(**crit)
    h = v = None
    if "horizontal" in doc:
        hd = doc["horizontal"]
        pis = [PI(**p) for p in hd["pis"]]
        h = HorizontalAlignment(pis, parse_station(hd.get("start_station", 0)), hd.get("name", "CL"))
    if "vertical" in doc:
        vd = doc["vertical"]
        pvis = [PVI(parse_station(p["station"]), p["elevation"], p.get("length", 0.0), p.get("name"))
                for p in vd["pvis"]]
        v = VerticalAlignment(pvis, vd.get("name", "PGL"))
    dirs = [str((base_dir or Path.cwd()) / d) for d in doc.get("standards_dirs", [])]
    return Project(doc.get("name", "project"), criteria, h, v, dirs)


def load_project(path: str | Path) -> Project:
    path = Path(path)
    with path.open() as fh:
        return project_from_dict(yaml.safe_load(fh), path.parent)
