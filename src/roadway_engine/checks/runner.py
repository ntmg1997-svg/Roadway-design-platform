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
    # Facility type from the standard's facility table (NCDOT RDM Table 3-5), e.g.
    # "rural_arterial_collector". Drives emax selection and spiral policy when given.
    facility_type: str | None = None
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
    results: list[CheckResult] = []
    emax, facility = _resolve_emax(criteria, std, results)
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
        results += _horizontal_checks(horizontal, criteria, std, emax, ssd, facility, vertical)
    if vertical is not None:
        results += _vertical_checks(vertical, criteria, std, ssd)
    return Report(std, criteria, emax, horizontal, vertical, results)


def _resolve_emax(c: DesignCriteria, std: Standard, results: list) -> tuple[object, dict | None]:
    """Pick emax: project value, else the facility table, else the standard default."""
    facility = None
    if c.facility_type:
        facility, fcit = std.facility(c.facility_type)
        allowed = [float(x) for x in facility["emax_allowed"]]
        notes = [facility["emax_note"]] if facility.get("emax_note") else []
        if c.emax is not None:
            ok = any(abs(c.emax - a) < 1e-9 for a in allowed)
            emax = _Override(c.emax)
            status = PASS if ok else FAIL
            if not ok:
                notes.append("The project emax is not one of the superelevation tables allowed for this facility.")
        else:
            emax = _Override(allowed[0], fcit)
            status = INFO
            if len(allowed) > 1:
                notes.append(f"More than one table is allowed; using {allowed[0]:.2f}. Set emax to choose.")
        results.append(CheckResult(
            "Maximum superelevation rate for facility", facility["label"], "All", status,
            None, emax.value, "", f"in {', '.join(f'{a:.2f}' for a in allowed)}",
            "emax from the agency superelevation guidelines table",
            {"facility_type": c.facility_type, "emax": emax.value, "allowed": ", ".join(map(str, allowed))},
            [fcit], notes,
        ))
        if c.facility_type == "curb_and_gutter" and std.has_param("curb_gutter_max_design_speed_mph"):
            lim = std.param("curb_gutter_max_design_speed_mph")
            results.append(CheckResult(
                "Curb and gutter design speed", facility["label"], "All",
                PASS if c.design_speed_mph <= lim.value else FAIL, lim.value, c.design_speed_mph,
                "mph", "<=", "Vd <= limit for curb and gutter", {"V_mph": c.design_speed_mph}, [lim.citation],
            ))
        return emax, facility
    if c.emax is not None:
        return _Override(c.emax), None
    return std.param("emax_default"), None


@dataclass(frozen=True)
class _Override:
    value: float
    citation: Citation = PROJECT


def _design_ssd_for_curve(std, V, ssd, vertical, cv):
    """SSD for a horizontal curve: grade-adjusted (downgrade governs on a two-way road)
    when the standard has a grade table and a profile covers the curve."""
    if vertical is None or "stopping_sight_distance_on_grade_ft" not in std.grade_tables:
        return ssd, None
    mid = 0.5 * (cv.ts_station + cv.st_station)
    if not (vertical.start_station <= mid <= vertical.end_station):
        return ssd, None
    g = abs(vertical.grade_at(mid)) * 100
    try:
        v = std.lookup_grade("stopping_sight_distance_on_grade_ft", V, -g)
    except KeyError:
        return ssd, None
    if v.value <= ssd.value:
        return ssd, g
    return v, g


def _horizontal_checks(h, c, std, emax, ssd, facility=None, vertical=None) -> list[CheckResult]:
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

        policy = (facility or {}).get("spirals")
        if policy == "required" and not cv.has_spirals:
            out.append(CheckResult(
                "Spiral transitions required", label, loc, FAIL, None, None, "", "",
                "facility requires spiral transitions", {"facility": facility["label"]},
                [std.facility(c.facility_type)[1]],
            ))
        elif policy == "prohibited" and cv.has_spirals:
            out.append(CheckResult(
                "Spiral transitions not allowed", label, loc, FAIL, None, None, "", "",
                "facility does not allow spiral transitions", {"facility": facility["label"]},
                [std.facility(c.facility_type)[1]],
            ))

        if cv.has_spirals and R >= rmin - 1e-6:
            strict = std.has_param("spiral_length_equals_runoff")
            cits = [mrg.citation, ENGINE]
            if strict:
                cits.insert(0, std.param("spiral_length_equals_runoff").citation)
            for which, ls in (("entry", cv.ls_in), ("exit", cv.ls_out)):
                if ls <= 0:
                    continue
                ok = ls >= lr - 1e-6
                out.append(CheckResult(
                    f"Spiral length vs superelevation runoff ({which})", label, loc,
                    PASS if ok else (FAIL if strict else WARN), lr, ls, "ft", ">=",
                    "Lr = (w n1) ed bw / delta; spiral length = runoff length",
                    {"e_pct": e_pct, "max_relative_gradient_pct": mrg.value, "w_ft": c.lane_width_ft,
                     "n1": c.lanes_rotated},
                    cits,
                    [] if ok else ["The spiral is shorter than the runoff needed, so the edge of pavement "
                                   "would rotate faster than the maximum relative gradient."],
                ))

        ssd_c, g_c = _design_ssd_for_curve(std, V, ssd, vertical, cv)
        hso = F.horizontal_sightline_offset(R, ssd_c.value)
        clearance = c.sightline_clearance_ft.get(cv.pi_index, c.sightline_clearance_ft.get(cv.name or ""))
        notes = ["R is taken as the centreline radius; use the inside-lane centre radius for final checks."]
        if g_c is not None:
            notes.append(f"Grade at mid-curve is {g_c:.2f}%; SSD {ssd_c.value:.0f} ft "
                         f"{'(downgrade, interpolated)' if ssd_c.interpolated else ''} used for a two-way road.")
        if ssd_c.value > cv.arc_length:
            notes.append(
                f"SSD ({ssd_c.value:.0f} ft) exceeds the circular arc length ({cv.arc_length:.0f} ft); "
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
                inputs={"R_ft": R, "S_ft": ssd_c.value},
                citations=[ssd_c.citation, ENGINE],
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
    if c.min_grade_pct is not None:
        min_g = _Override(c.min_grade_pct)
    elif std.has_param("min_grade_pct"):
        min_g = std.param("min_grade_pct")
    else:
        min_g = None
    k_drain = std.param("k_drainage_review") if std.has_param("k_drainage_review") else None

    for i, g in enumerate(v.grades):
        g_pct = abs(g * 100)
        loc = f"{format_station(v.pvis[i].station)} to {format_station(v.pvis[i + 1].station)}"
        if c.max_grade_pct is not None:
            out.append(CheckResult(
                "Maximum grade", f"Grade {i + 1}", loc,
                PASS if g_pct <= c.max_grade_pct + 1e-9 else FAIL,
                c.max_grade_pct, g_pct, "%", "<=", "|g| <= g_max", {"g_pct": g * 100}, [PROJECT],
            ))
        if min_g is not None:
            out.append(CheckResult(
                "Minimum grade", f"Grade {i + 1}", loc,
                PASS if g_pct >= min_g.value - 1e-9 else WARN,
                min_g.value, g_pct, "%", ">=", "|g| >= g_min (check within vertical curves too)",
                {"g_pct": g * 100}, [min_g.citation],
                [min_g.citation.note] if g_pct < min_g.value - 1e-9 and min_g.citation.note else [],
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

        if k_drain is not None and vc.k_value is not None:
            out.append(CheckResult(
                "Drainage review for flat vertical curve", label, loc,
                PASS if vc.k_value <= k_drain.value else WARN, k_drain.value, vc.k_value, "", "<=",
                "K <= limit, otherwise coordinate with Hydraulics", {"K": vc.k_value}, [k_drain.citation],
                [] if vc.k_value <= k_drain.value else
                ["K exceeds the review limit: coordinate with the Hydraulics Unit on hydroplaning and drainage."],
            ))

        l_min = lfac.value * V
        out.append(CheckResult(
            "Minimum vertical curve length (appearance)", label, loc,
            PASS if vc.length >= l_min - 1e-6 else WARN,
            l_min, vc.length, "ft", ">=", "L >= 3 V", {"V_mph": V}, [lfac.citation],
        ))
    return out
