"""Load design-standard tables with inheritance (state overlay -> AASHTO base).

Every value carries its citation, so a check can say exactly where a number came from
and whether it is a verified transcription or a placeholder.
"""

from __future__ import annotations

import bisect
from dataclasses import dataclass, field
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).parent / "data"


@dataclass(frozen=True)
class Citation:
    standard: str  # standard id the value was resolved from (e.g. "aashto_2018", "ncdot")
    source: str  # human title of the source document
    ref: str  # section / table / equation
    status: str  # published | computed | placeholder
    verified: bool
    note: str | None = None
    confirmed_by: tuple[str, ...] = ()

    def label(self) -> str:
        flags = []
        if self.status == "placeholder":
            flags.append("PLACEHOLDER")
        if not self.verified:
            flags.append("unverified transcription")
        tail = f" [{', '.join(flags)}]" if flags else ""
        conf = f"; confirmed by {'; '.join(self.confirmed_by)}" if self.confirmed_by else ""
        return f"{self.source}, {self.ref}{conf}{tail}"


@dataclass(frozen=True)
class Value:
    value: float
    citation: Citation
    interpolated: bool = False


@dataclass
class Standard:
    id: str
    name: str
    chain: list[str]
    parameters: dict[str, dict] = field(default_factory=dict)
    tables: dict[str, dict] = field(default_factory=dict)
    grade_tables: dict[str, dict] = field(default_factory=dict)
    facility_types: dict | None = None
    sources: dict[str, dict] = field(default_factory=dict)
    confirmations: dict[str, str] = field(default_factory=dict)

    def _citation(self, entry: dict) -> Citation:
        src = self.sources.get(entry.get("source"), {})
        title = src.get("title", entry.get("source", "unknown source"))
        if src.get("year"):
            title = f"{title} ({src['year']})"
        return Citation(
            standard=entry["_from"],
            source=title,
            ref=entry.get("ref", ""),
            status=entry.get("status", "placeholder"),
            verified=bool(entry.get("verified", False)),
            note=entry.get("note"),
            confirmed_by=tuple(self.confirmations.get(c, c) for c in entry.get("confirmed_by", [])),
        )

    def param(self, key: str) -> Value:
        if key not in self.parameters:
            raise KeyError(f"Standard {self.id!r} has no parameter {key!r}")
        e = self.parameters[key]
        return Value(float(e["value"]), self._citation(e))

    def lookup(self, table: str, speed_mph: float, interpolate: bool = False) -> Value:
        """Look up a design-speed table. Exact speeds only unless interpolate=True."""
        if table not in self.tables:
            raise KeyError(f"Standard {self.id!r} has no table {table!r}")
        e = self.tables[table]
        vals = {float(k): float(v) for k, v in e["values"].items()}
        cit = self._citation(e)
        if float(speed_mph) in vals:
            return Value(vals[float(speed_mph)], cit)
        keys = sorted(vals)
        if not interpolate or speed_mph < keys[0] or speed_mph > keys[-1]:
            raise KeyError(
                f"Design speed {speed_mph} mph is not in {table} "
                f"({keys[0]:g}-{keys[-1]:g} mph in 5 mph steps)."
            )
        i = bisect.bisect_left(keys, speed_mph)
        lo, hi = keys[i - 1], keys[i]
        t = (speed_mph - lo) / (hi - lo)
        return Value(vals[lo] + t * (vals[hi] - vals[lo]), cit, interpolated=True)

    def has_param(self, key: str) -> bool:
        return key in self.parameters

    def lookup_grade(self, table: str, speed_mph: float, grade_pct: float) -> Value:
        """Look up a speed x grade table, interpolating linearly between grade columns."""
        if table not in self.grade_tables:
            raise KeyError(f"Standard {self.id!r} has no grade table {table!r}")
        e = self.grade_tables[table]
        grades = [float(g) for g in e["grades"]]
        rows = {float(k): v for k, v in e["values"].items()}
        if float(speed_mph) not in rows:
            raise KeyError(f"Design speed {speed_mph} mph is not in {table}.")
        row = [float(v) for v in rows[float(speed_mph)]]
        if grade_pct < grades[0] or grade_pct > grades[-1]:
            raise KeyError(f"Grade {grade_pct:.2f}% is outside {table} ({grades[0]:g} to {grades[-1]:g}%).")
        cit = self._citation(e)
        if grade_pct in grades:
            return Value(row[grades.index(grade_pct)], cit)
        i = bisect.bisect_left(grades, grade_pct)
        t = (grade_pct - grades[i - 1]) / (grades[i] - grades[i - 1])
        return Value(row[i - 1] + t * (row[i] - row[i - 1]), cit, interpolated=True)

    def facility(self, facility_type: str) -> tuple[dict, Citation]:
        if not self.facility_types:
            raise KeyError(f"Standard {self.id!r} defines no facility types.")
        types = self.facility_types["types"]
        if facility_type not in types:
            raise KeyError(f"Unknown facility type {facility_type!r} for {self.id}; choose from {sorted(types)}.")
        return types[facility_type], self._citation(self.facility_types)

    def placeholders(self) -> list[str]:
        out = [k for k, e in self.parameters.items() if e.get("status") == "placeholder"]
        out += [k for k, e in self.tables.items() if e.get("status") == "placeholder"]
        return out


def available_standards() -> list[str]:
    return sorted(p.stem for p in DATA_DIR.glob("*.yaml"))


def _read(std_id: str, search: list[Path]) -> dict:
    for d in search:
        p = d / f"{std_id}.yaml"
        if p.exists():
            with p.open() as fh:
                return yaml.safe_load(fh)
    raise FileNotFoundError(f"No standard file {std_id}.yaml in {[str(s) for s in search]}")


def load_standard(std_id: str, extra_dirs: list[str | Path] | None = None) -> Standard:
    """Load a standard and resolve its `inherits` chain. Later (child) values win.

    `extra_dirs` lets a project supply its own YAML (e.g. a verified agency table set)
    ahead of the bundled data.
    """
    search = [Path(d) for d in (extra_dirs or [])] + [DATA_DIR]
    chain: list[dict] = []
    seen: set[str] = set()
    cur: str | None = std_id
    while cur:
        if cur in seen:
            raise ValueError(f"Circular inheritance at {cur!r}")
        seen.add(cur)
        doc = _read(cur, search)
        chain.append(doc)
        cur = doc.get("inherits")

    std = Standard(id=chain[0]["id"], name=chain[0]["name"], chain=[d["id"] for d in chain])
    for doc in reversed(chain):  # base first, overlays override
        std.sources.update(doc.get("sources") or {})
        std.confirmations.update(doc.get("confirmations") or {})
        for k, e in (doc.get("parameters") or {}).items():
            std.parameters[k] = {**e, "_from": doc["id"]}
        for k, e in (doc.get("tables") or {}).items():
            std.tables[k] = {**e, "_from": doc["id"]}
        for k, e in (doc.get("grade_tables") or {}).items():
            std.grade_tables[k] = {**e, "_from": doc["id"]}
        if doc.get("facility_types"):
            std.facility_types = {**doc["facility_types"], "_from": doc["id"]}
    return std
