import json
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from roadway_engine import PI, PVI, DesignCriteria, HorizontalAlignment, VerticalAlignment, run_checks
from roadway_engine.cli import main
from roadway_engine.export.landxml import to_landxml
from roadway_engine.project import load_project

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples" / "sample_project.yaml"


def by_check(report, name):
    return [r for r in report.results if r.check.startswith(name)]


def test_sample_project_passes():
    proj = load_project(SAMPLE)
    rep = proj.run()
    assert rep.passed, [r.to_dict() for r in rep.results if r.status == "FAIL"]
    assert rep.standard.chain == ["ncdot", "aashto_2018"]
    md = rep.to_markdown()
    assert "unverified transcription" in md and "NCDOT Roadway Design Manual" in md
    json.dumps(rep.to_dict())


def test_radius_below_minimum_fails():
    h = HorizontalAlignment([PI(0, 0), PI(1500, 0, radius=600), PI(2500, 800)])
    rep = run_checks(DesignCriteria(50), h)
    r = by_check(rep, "Minimum radius")[0]
    assert r.status == "FAIL"
    assert r.required == pytest.approx(757.58, abs=0.01)
    assert not rep.passed
    assert not by_check(rep, "Superelevation")  # no e when R < Rmin


def test_short_crest_fails_and_cites_table():
    v = VerticalAlignment([PVI(0, 100), PVI(1000, 140, 400), PVI(2000, 100)])  # A = 8
    rep = run_checks(DesignCriteria(50), vertical=v)
    r = by_check(rep, "Crest")[0]
    assert r.status == "FAIL"
    assert r.required == pytest.approx(8 * 425**2 / 2158.0, rel=1e-3)
    assert any("Table 3-35" in c.ref for c in r.citations)


def test_sag_pass_and_appearance_warning():
    v = VerticalAlignment([PVI(0, 100), PVI(1000, 99.5, 100), PVI(2000, 99.5)])  # A = 0.05
    rep = run_checks(DesignCriteria(50), vertical=v)
    assert by_check(rep, "Sag")[0].status in ("PASS", "WARN")
    assert by_check(rep, "Minimum vertical curve length")[0].status == "WARN"


def test_sightline_clearance():
    h = HorizontalAlignment([PI(0, 0), PI(1500, 0, radius=800, name="C1"), PI(2500, 800)])
    rep = run_checks(DesignCriteria(50, sightline_clearance_ft={"C1": 10}), h)
    r = by_check(rep, "Horizontal sightline")[0]
    assert r.status == "FAIL" and r.required > 10


def test_spiral_too_short_fails():
    h = HorizontalAlignment([PI(0, 0), PI(3000, 0, radius=1500, ls_in=100, ls_out=100), PI(5000, 1500)])
    rep = run_checks(DesignCriteria(50), h)
    assert all(r.status == "FAIL" for r in by_check(rep, "Spiral length"))


def test_emax_override_cited_as_project():
    h = HorizontalAlignment([PI(0, 0), PI(1500, 0, radius=900), PI(2500, 800)])
    rep = run_checks(DesignCriteria(50, emax=0.06), h)
    r = by_check(rep, "Minimum radius")[0]
    assert r.status == "PASS" and r.required == pytest.approx(2500 / (15 * 0.20))
    assert r.citations[0].source == "Project design criteria"


def test_landxml_export_roundtrip():
    proj = load_project(SAMPLE)
    xml = to_landxml(proj.horizontal, proj.vertical)
    ns = {"l": "http://www.landxml.org/schema/LandXML-1.2"}
    root = ET.fromstring(xml)
    cg = root.find("l:Alignments/l:Alignment/l:CoordGeom", ns)
    kinds = [el.tag.split("}")[1] for el in cg]
    assert kinds.count("Spiral") == 2 and kinds.count("Curve") == 3
    assert len(kinds) == len(proj.horizontal.elements)
    total = sum(float(el.get("length")) for el in cg)
    assert total == pytest.approx(proj.horizontal.length, abs=1e-4)
    first = cg[0].find("l:Start", ns).text.split()
    assert float(first[0]) == pytest.approx(700000.0) and float(first[1]) == pytest.approx(2000000.0)
    pa = root.find("l:Alignments/l:Alignment/l:Profile/l:ProfAlign", ns)
    assert [el.tag.split("}")[1] for el in pa] == ["PVI", "ParaCurve", "ParaCurve", "PVI"]


def test_cli(tmp_path):
    out, js, lx = tmp_path / "r.md", tmp_path / "r.json", tmp_path / "a.xml"
    code = main([str(SAMPLE), "--out", str(out), "--json", str(js), "--landxml", str(lx)])
    assert code == 0
    assert out.read_text().startswith("# Geometric design check report")
    assert json.loads(js.read_text())["passed"] is True
    assert lx.read_text().startswith("<?xml")


def ncdot_curve(**pi_kw):
    return HorizontalAlignment([PI(0, 0), PI(3000, 0, radius=1500, name="C1", **pi_kw), PI(5000, 1500)])


def test_facility_sets_emax():
    rep = run_checks(DesignCriteria(45, facility_type="urban_collector_50mph_or_less"), ncdot_curve())
    assert rep.emax.value == 0.04
    r = by_check(rep, "Maximum superelevation rate")[0]
    assert r.status == "INFO" and any("Table 3-5" in c.ref for c in r.citations)


def test_facility_rejects_wrong_emax():
    rep = run_checks(DesignCriteria(45, facility_type="urban_collector_50mph_or_less", emax=0.08), ncdot_curve())
    assert by_check(rep, "Maximum superelevation rate")[0].status == "FAIL"


def test_interstate_requires_spirals():
    rep = run_checks(DesignCriteria(70, facility_type="interstate_freeway"),
                     HorizontalAlignment([PI(0, 0), PI(5000, 0, radius=3000), PI(9000, 2000)]))
    assert by_check(rep, "Spiral transitions required")[0].status == "FAIL"


def test_curb_and_gutter_rules():
    rep = run_checks(DesignCriteria(55, facility_type="curb_and_gutter"), ncdot_curve(ls_in=200, ls_out=200))
    assert by_check(rep, "Spiral transitions not allowed")[0].status == "FAIL"
    assert by_check(rep, "Curb and gutter design speed")[0].status == "FAIL"


def test_ncdot_spiral_must_cover_runoff():
    # 60 mph, emax .08, R 1500: e is high, so a 160 ft spiral is shorter than the runoff
    h = HorizontalAlignment([PI(0, 0), PI(4000, 0, radius=1500, ls_in=160, ls_out=160), PI(7000, 2000)])
    rep = run_checks(DesignCriteria(60, lanes_rotated=1.5), h)
    rr = by_check(rep, "Spiral length vs superelevation runoff")
    assert rr and all(r.status == "FAIL" for r in rr)
    assert any("Section 3.3.2" in c.ref for c in rr[0].citations)
    # the AASHTO base only warns
    rep2 = run_checks(DesignCriteria(60, standard="aashto_2018", lanes_rotated=1.5), h)
    assert all(r.status == "WARN" for r in by_check(rep2, "Spiral length vs superelevation runoff"))


def test_ncdot_min_grade_and_k_drainage():
    v = VerticalAlignment([PVI(0, 100), PVI(1000, 103, 1000), PVI(2000, 103.0)])  # 0.3% then 0%, K = 333
    rep = run_checks(DesignCriteria(50), vertical=v)
    assert {r.status for r in by_check(rep, "Minimum grade")} == {"WARN"}
    assert by_check(rep, "Minimum grade")[0].required == 0.5
    assert by_check(rep, "Drainage review")[0].status == "WARN"


def test_sightline_uses_downgrade_ssd():
    h = HorizontalAlignment([PI(0, 0), PI(1500, 0, radius=1200, name="C1"), PI(2500, 800)])
    v = VerticalAlignment([PVI(0, 200), PVI(h.end_station, 200 - 0.06 * h.end_station)])  # -6% throughout
    rep = run_checks(DesignCriteria(50), h, v)
    r = by_check(rep, "Horizontal sightline")[0]
    assert r.inputs["S_ft"] == 474
