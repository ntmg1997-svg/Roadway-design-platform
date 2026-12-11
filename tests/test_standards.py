import pytest

from roadway_engine.standards.loader import available_standards, load_standard


def test_available():
    assert {"aashto_2018", "ncdot", "scdot", "gdot"} <= set(available_standards())


@pytest.mark.parametrize("sid", ["ncdot", "gdot", "scdot"])
def test_state_inherits_aashto(sid):
    s = load_standard(sid)
    assert s.chain == [sid, "aashto_2018"]
    ssd = s.lookup("stopping_sight_distance_ft", 50)
    assert ssd.value == 425
    assert ssd.citation.standard == "aashto_2018"
    em = s.param("emax_default")
    assert em.citation.standard == sid
    assert em.citation.status == "placeholder"
    assert "PLACEHOLDER" in em.citation.label()


def test_every_entry_cited():
    for sid in available_standards():
        s = load_standard(sid)
        for k, e in {**s.parameters, **s.tables}.items():
            assert e.get("source") in s.sources, (sid, k)
            assert e.get("ref"), (sid, k)
            assert e.get("status") in {"published", "computed", "placeholder"}, (sid, k)


def test_lookup_rejects_unlisted_speed_unless_interpolating():
    s = load_standard("aashto_2018")
    with pytest.raises(KeyError):
        s.lookup("stopping_sight_distance_ft", 47)
    v = s.lookup("stopping_sight_distance_ft", 47, interpolate=True)
    assert v.interpolated and 360 < v.value < 425


def test_project_override_dir(tmp_path):
    (tmp_path / "ncdot.yaml").write_text(
        """
id: ncdot
name: NCDOT verified
inherits: aashto_2018
sources: {RDM: {title: NCDOT RDM, year: 2026}}
parameters:
  emax_default: {value: 0.06, source: RDM, ref: Table X, status: published, verified: true}
"""
    )
    s = load_standard("ncdot", [tmp_path])
    assert s.param("emax_default").value == 0.06
    assert s.param("emax_default").citation.verified
