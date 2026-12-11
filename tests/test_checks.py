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
    assert "PLACEHOLDER" in md and "Table 3-1" in md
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
    assert any("Table 3-34" in c.ref for c in r.citations)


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
