"""Markdown rendering of a check report, with every value tied to its citation."""

from __future__ import annotations

from ..stationing import format_station


def _fmt(v, units=""):
    if v is None:
        return "-"
    if isinstance(v, float):
        s = f"{v:,.2f}".rstrip("0").rstrip(".")
    else:
        s = str(v)
    return f"{s} {units}".strip()


def _table(rows: list[dict]) -> list[str]:
    if not rows:
        return []
    keys = list(dict.fromkeys(k for r in rows for k in r))
    lines = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    for r in rows:
        lines.append("| " + " | ".join(str(r.get(k, "")) for k in keys) + " |")
    return lines


def render_markdown(report) -> str:
    std, c = report.standard, report.criteria
    s = report.summary
    L: list[str] = []
    L.append("# Geometric design check report")
    L.append("")
    L.append(f"* Standard: **{std.name}** (resolution order: {' -> '.join(std.chain)})")
    L.append(f"* Design speed: **{c.design_speed_mph:g} mph**")
    L.append(f"* emax: **{report.emax.value * 100:g}%** ({report.emax.citation.label()})")
    if report.horizontal:
        h = report.horizontal
        L.append(f"* Horizontal alignment: {h.name}, {format_station(h.start_station)} to "
                 f"{format_station(h.end_station)} ({h.length:,.2f} ft)")
    if report.vertical:
        v = report.vertical
        L.append(f"* Profile: {v.name}, {format_station(v.start_station)} to {format_station(v.end_station)}")
    L.append(f"* Result: **{'PASS' if report.passed else 'FAIL'}**: "
             f"{s['PASS']} pass, {s['FAIL']} fail, {s['WARN']} warning, {s['INFO']} info")
    L.append("")

    unverified = report.unverified_citations()
    if unverified:
        L.append("> **Source status.** The values below come from sources whose transcription has not "
                 "been verified, or are placeholders. Confirm each against the governing document "
                 "before this report is used for design:")
        for u in unverified:
            L.append(f"> * {u}")
        L.append("")

    if report.horizontal and report.horizontal.curves:
        L.append("## Horizontal curve data")
        L.append("")
        L += _table([cv.to_dict() for cv in report.horizontal.curves])
        L.append("")
    if report.vertical:
        L.append("## Profile grades")
        L.append("")
        L += _table(report.vertical.grade_table())
        L.append("")
        if report.vertical.curves:
            L.append("## Vertical curve data")
            L.append("")
            rows = []
            for vc in report.vertical.curves:
                d = vc.to_dict()
                tp = d.pop("high_point", None) or d.pop("low_point", None)
                if tp:
                    d["high/low point"] = f"{tp['station']} / {tp['elevation_ft']}"
                rows.append(d)
            L += _table(rows)
            L.append("")

    L.append("## Check summary")
    L.append("")
    L.append("| # | Check | Element | Location | Required | Provided | Status |")
    L.append("|---|---|---|---|---|---|---|")
    for i, r in enumerate(report.results, 1):
        req = _fmt(r.required, r.units)
        if r.comparison and r.comparison not in (">=", "<="):
            req = f"{r.comparison} {r.units}"
        L.append(f"| {i} | {r.check} | {r.element} | {r.location} | {req} | "
                 f"{_fmt(r.provided, r.units)} | **{r.status}** |")
    L.append("")

    L.append("## Check details")
    L.append("")
    for i, r in enumerate(report.results, 1):
        L.append(f"### {i}. {r.check}: {r.element} ({r.status})")
        L.append("")
        L.append(f"* Location: {r.location}")
        L.append(f"* Equation: `{r.equation}`")
        L.append("* Inputs: " + ", ".join(f"{k} = {_fmt(v)}" for k, v in r.inputs.items()))
        if r.required is not None:
            cmp = f" ({r.comparison})" if r.comparison else ""
            L.append(f"* Required{cmp}: {_fmt(r.required, r.units)}; provided: {_fmt(r.provided, r.units)}")
        L.append("* Sources:")
        for cit in r.citations:
            L.append(f"  * {cit.label()}")
        for n in r.notes:
            L.append(f"* Note: {n}")
        L.append("")
    return "\n".join(L)
