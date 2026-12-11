"""Deterministic design-check runner.

The runner decides pass/fail. Nothing here calls an AI model: an assistant may propose
geometry, but only these checks (with cited inputs) say whether it meets criteria.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from ..geometry.horizontal import HorizontalAlignment
from ..geometry.vertical import VerticalAlignment
from ..stationing import format_station
from ..standards.loader import Citation, Standard, load_standard
from . import formulas as F

PASS, FAIL, WARN, INFO = "PASS", "FAIL", "WARN", "INFO"


@dataclass
class DesignCriteria:
    design_speed_mph: float
    standard: str = "ncdot"
    emax: float | None = None  # override the standard's default emax (decimal)
    lane_width_ft: float = 12.0
    lanes_rotated: float = 1.0
    normal_crown_pct: float = 2.0
    # Lateral clearance from the centre of the inside lane to the nearest sight obstruction,
    # per horizontal curve, keyed by PI index or PI name. Missing -> reported as required only.
    sightline_clearance_ft: dict[str | int, float] = field(default_factory=dict)
    max_grade_pct: float | None = None  # project criterion, if known
    min_grade_pct: float | None = None  # e.g. curb-and-gutter drainage minimum


@dataclass
class CheckResult:
    check: str
    element: str
    location: str
    status: str
    required: float | None
    provided: float | None
    units: str
    comparison: str  # e.g. ">=" means provided must be >= required
    equation: str
    inputs: dict
    citations: list[Citation]
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "check": self.check,
            "element": self.element,
            "location": self.location,
            "status": self.status,
            "required": _r(self.required),
            "provided": _r(self.provided),
            "units": self.units,
            "comparison": self.comparison,
            "equation": self.equation,
            "inputs": {k: _r(v) for k, v in self.inputs.items()},
            "citations": [c.label() for c in self.citations],
            "notes": self.notes,
        }


def _r(v, nd=3):
    if isinstance(v, float):
        if math.isinf(v):
            return "inf"
        return round(v, nd)
    return v


ENGINE = Citation("engine", "roadway_engine", "computed from the cited equation", "computed", True)
PROJECT = Citation("project", "Project design criteria", "user-supplied input", "published", True)


@dataclass
class Report:
    standard: Standard
    criteria: DesignCriteria
    emax: object
    horizontal: HorizontalAlignment | None
    vertical: VerticalAlignment | None
    results: list[CheckResult]

    @property
    def summary(self) -> dict[str, int]:
        out = {PASS: 0, FAIL: 0, WARN: 0, INFO: 0}
        for r in self.results:
            out[r.status] += 1
        return out

    @property
    def passed(self) -> bool:
        return self.summary[FAIL] == 0

    def unverified_citations(self) -> list[str]:
        seen = []
        for r in self.results:
            for c in r.citations:
                lbl = c.label()
                if (c.status == "placeholder" or not c.verified) and lbl not in seen:
                    seen.append(lbl)
        return seen

    def to_dict(self) -> dict:
        return {
            "standard": {"id": self.standard.id, "name": self.standard.name, "chain": self.standard.chain},
            "design_speed_mph": self.criteria.design_speed_mph,
            "emax": self.emax.value,
            "summary": self.summary,
            "passed": self.passed,
            "horizontal_curves": [c.to_dict() for c in self.horizontal.curves] if self.horizontal else [],
            "vertical_curves": [c.to_dict() for c in self.vertical.curves] if self.vertical else [],
            "results": [r.to_dict() for r in self.results],
            "unverified_sources": self.unverified_citations(),
        }

    def to_markdown(self) -> str:
        from .report import render_markdown

        return render_markdown(self)


def run_checks(
    criteria: DesignCriteria,
    horizontal: HorizontalAlignment | None = None,
    vertical: VerticalAlignment | None = None,
    standard: Standard | None = None,
) -> Report:
    std = standard or load_standard(criteria.standard)
    V = criteria.design_speed_mph
    if criteria.emax is not None:
        emax = _Override(criteria.emax)
    else:
        emax = std.param("emax_default")

    results: list[CheckResult] = []
    ssd = std.lookup("stopping_sight_distance_ft", V)
    t = std.param("brake_reaction_time_s")
    a = std.param("deceleration_rate_ft_s2")
    ssd_eq = F.ssd_level(V, t.value, a.value)
    results.append(
        CheckResult(
            check="Stopping sight distance (design value)",
            element="Project",
            location="All",
            status=INFO,
            required=ssd.value,
            provided=None,
            units="ft",
            comparison="",
            equation="SSD = 1.47 V t + 1.075 V^2 / a",
            inputs={"V_mph": V, "t_s": t.value, "a_ft_s2": a.value, "SSD_equation_ft": ssd_eq},
            citations=[ssd.citation, t.citation, a.citation],
            notes=[f"Equation gives {ssd_eq:.1f} ft; the rounded table value {ssd.value:g} ft governs."],
        )
    )
    if horizontal is not None:
        results += _horizontal_checks(horizontal, criteria, std, emax, ssd)
    if vertical is not None:
        results += _vertical_checks(vertical, criteria, std, ssd)
    return Report(std, criteria, emax, horizontal, vertical, results)


@dataclass(frozen=True)
class _Override:
    value: float
    citation: Citation = PROJECT


def _horizontal_checks(h, c, std, emax, ssd) -> list[CheckResult]:
    V = c.design_speed_mph
    out: list[CheckResult] = []
    fmax = std.lookup("side_friction_fmax", V)
    vr = std.lookup("average_running_speed_mph", V)
    rmin = F.min_radius(V, emax.value, fmax.value)
    for cv in h.curves:
        label = cv.name or f"PI {cv.pi_index}"
        loc = f"{format_station(cv.ts_station)} to {format_station(cv.st_station)}"
        R = cv.radius

        out.append(
            CheckResult(
                check="Minimum radius",
                element=label,
                location=loc,
                status=PASS if R >= rmin - 1e-6 else FAIL,
                required=rmin,
                provided=R,
                units="ft",
                comparison=">=",
                equation="Rmin = V^2 / (15 (emax + fmax))",
                inputs={"V_mph": V, "emax": emax.value, "fmax": fmax.value},
                citations=[emax.citation, fmax.citation],
            )
        )

        if R >= rmin - 1e-6:
            e, f = F.superelevation_method5(R, V, emax.value, fmax.value, vr.value)
            e_pct = math.ceil(round(e * 100, 6) * 10) / 10  # round up to 0.1 %
            mrg = std.lookup("max_relative_gradient_percent", V)
            lr, lt = F.superelevation_runoff(
                e_pct, mrg.value, c.lane_width_ft, c.lanes_rotated, c.normal_crown_pct
            )
            out.append(
                CheckResult(
                    check="Superelevation rate (AASHTO Method 5)",
                    element=label,
                    location=loc,
                    status=INFO,
                    required=e_pct,
                    provided=None,
                    units="%",
                    comparison="",
                    equation="Method 5 parabolic distribution of f; e = V^2/(15R) - f",
                    inputs={
                        "R_ft": R, "V_mph": V, "VR_mph": vr.value, "emax": emax.value,
                        "fmax": fmax.value, "e_exact_pct": e * 100, "f": f,
                        "runoff_Lr_ft": lr, "tangent_runout_Lt_ft": lt,
                    },
                    citations=[emax.citation, fmax.citation, vr.citation, mrg.citation],
                    notes=[
                        f"Design e = {e_pct:.1f}% (rounded up to 0.1%). Runoff Lr = {lr:.0f} ft and "
                        f"runout Lt = {lt:.0f} ft for {c.lanes_rotated:g} x {c.lane_width_ft:g} ft "
                        f"lane(s) rotated, Green Book Eqs. 3-23/3-24.",
                        "Compare to the agency's published superelevation table before design use.",
                    ],
                )
            )

        if cv.has_spirals:
            pmin, pmax, cc = (std.param(k) for k in ("spiral_p_min_ft", "spiral_p_max_ft", "spiral_c_ft_s3"))
            ls_min, ls_max = F.spiral_length_limits(R, V, pmin.value, pmax.value, cc.value)
            for which, ls in (("entry", cv.ls_in), ("exit", cv.ls_out)):
                if ls <= 0:
                    continue
                ok = ls_min - 1e-6 <= ls <= ls_max + 1e-6
                out.append(
                    CheckResult(
                        check=f"Spiral length ({which})",
                        element=label,
                        location=loc,
                        status=PASS if ok else FAIL,
                        required=ls_min,
                        provided=ls,
                        units="ft",
                        comparison=f"between {ls_min:.1f} and {ls_max:.1f}",
                        equation="Ls_min = max(sqrt(24 p_min R), 3.15 V^3/(R C)); Ls_max = sqrt(24 p_max R)",
                        inputs={"R_ft": R, "V_mph": V, "p_min": pmin.value, "p_max": pmax.value,
                                "C": cc.value, "Ls_max_ft": ls_max},
                        citations=[pmin.citation, pmax.citation, cc.citation],
                    )
                )

        hso = F.horizontal_sightline_offset(R, ssd.value)
        clearance = c.sightline_clearance_ft.get(cv.pi_index, c.sightline_clearance_ft.get(cv.name or ""))
        notes = ["R is taken as the centreline radius; use the inside-lane centre radius for final checks."]
        if ssd.value > cv.arc_length:
            notes.append(
                f"SSD ({ssd.value:g} ft) exceeds the circular arc length ({cv.arc_length:.0f} ft); "
                "the formula is conservative here. Confirm with a graphical sightline check."
            )
        if clearance is None:
            status, provided = INFO, None
            notes.append("No obstruction offset supplied; value shown is the clearance required.")
        else:
            status, provided = (PASS if clearance >= hso - 1e-6 else FAIL), float(clearance)
        out.append(
            CheckResult(
                check="Horizontal sightline offset (SSD)",
                element=label,
                location=loc,
                status=status,
                required=hso,
                provided=provided,
                units="ft",
                comparison=">=",
                equation="HSO = R [1 - cos(28.65 S / R)]",
                inputs={"R_ft": R, "S_ft": ssd.value},
                citations=[ssd.citation, ENGINE],
                notes=notes,
            )
        )
    return out


def _vertical_checks(v, c, std, ssd) -> list[CheckResult]:
    V = c.design_speed_mph
    out: list[CheckResult] = []
    h1 = std.param("driver_eye_height_ft")
    h2 = std.param("object_height_ft")
    hh = std.param("headlight_height_ft")
    beta = std.param("headlight_beam_angle_deg")
    lfac = std.param("min_vertical_curve_length_per_mph")

    for i, g in enumerate(v.grades):
        g_pct = abs(g * 100)
        loc = f"{format_station(v.pvis[i].station)} to {format_station(v.pvis[i + 1].station)}"
        if c.max_grade_pct is not None:
            out.append(CheckResult(
                "Maximum grade", f"Grade {i + 1}", loc,
                PASS if g_pct <= c.max_grade_pct + 1e-9 else FAIL,
                c.max_grade_pct, g_pct, "%", "<=", "|g| <= g_max", {"g_pct": g * 100}, [PROJECT],
            ))
        if c.min_grade_pct is not None:
            out.append(CheckResult(
                "Minimum grade", f"Grade {i + 1}", loc,
                PASS if g_pct >= c.min_grade_pct - 1e-9 else WARN,
                c.min_grade_pct, g_pct, "%", ">=", "|g| >= g_min (check within vertical curves too)",
                {"g_pct": g * 100}, [PROJECT],
            ))

    for vc in v.curves:
        label = vc.name or f"PVI {vc.pvi_index}"
        loc = f"{format_station(vc.vpc_station)} to {format_station(vc.vpt_station)}"
        A = vc.a_percent
        if vc.curve_type == "crest":
            l_req = F.crest_length_required(ssd.value, A, h1.value, h2.value)
            s_avail = F.crest_sight_distance(vc.length, A, h1.value, h2.value)
            k_tab = std.lookup("crest_k_ssd", V)
            eq = ("S<L: L = A S^2 / (200 (sqrt h1 + sqrt h2)^2); "
                  "S>L: L = 2S - 200 (sqrt h1 + sqrt h2)^2 / A")
            cits = [ssd.citation, h1.citation, h2.citation, k_tab.citation]
            inputs = {"A_pct": A, "S_ft": ssd.value, "h1_ft": h1.value, "h2_ft": h2.value}
            name = "Crest vertical curve, stopping sight distance"
        elif vc.curve_type == "sag":
            l_req = F.sag_length_required(ssd.value, A, hh.value, beta.value)
            s_avail = F.sag_sight_distance(vc.length, A, hh.value, beta.value)
            k_tab = std.lookup("sag_k_ssd", V)
            eq = "S<L: L = A S^2 / (200 (h + S tan b)); S>L: L = 2S - 200 (h + S tan b) / A"
            cits = [ssd.citation, hh.citation, beta.citation, k_tab.citation]
            inputs = {"A_pct": A, "S_ft": ssd.value, "h_ft": hh.value, "beta_deg": beta.value}
            name = "Sag vertical curve, headlight sight distance"
        else:
            continue
        inputs.update({"L_ft": vc.length, "K_provided": vc.k_value, "K_table": k_tab.value,
                       "SSD_available_ft": s_avail})
        status = PASS if vc.length >= l_req - 1e-6 else FAIL
        notes = [
            f"K provided = {vc.k_value:.1f}; tabulated design K = {k_tab.value:g} "
            f"(K is a check on the S<L case only).",
            f"Sight distance available on this curve = {s_avail:.0f} ft vs {ssd.value:g} ft required.",
        ]
        if status == PASS and vc.k_value is not None and vc.k_value < k_tab.value - 1e-6:
            status = WARN
            notes.append("Length satisfies the equation (S>L case) but K is below the tabulated value.")
        out.append(CheckResult(name, label, loc, status, l_req, vc.length, "ft", ">=", eq, inputs, cits, notes))

        l_min = lfac.value * V
        out.append(CheckResult(
            "Minimum vertical curve length (appearance)", label, loc,
            PASS if vc.length >= l_min - 1e-6 else WARN,
            l_min, vc.length, "ft", ">=", "L >= 3 V", {"V_mph": V}, [lfac.citation],
        ))
    return out
