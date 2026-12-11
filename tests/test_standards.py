import pytest

from roadway_engine.standards.loader import available_standards, load_standard


def test_available():
    assert {"aashto_2018", "ncdot", "scdot", "gdot"} <= set(available_standards())


@pytest.mark.parametrize("sid", ["gdot", "scdot"])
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
            for c in e.get("confirmed_by", []):
                assert c in s.confirmations, (sid, k, c)
            if e.get("verified") and e.get("_from") == "aashto_2018":
                assert e.get("confirmed_by"), (sid, k)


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


def test_ncdot_values_from_rdm():
    s = load_standard("ncdot")
    assert s.chain == ["ncdot", "aashto_2018"]
    ssd = s.lookup("stopping_sight_distance_ft", 85)
    assert ssd.value == 1010 and ssd.citation.verified and "Table 3-1" in ssd.citation.ref
    # NCDOT level SSD agrees with the AASHTO base for every shared speed
    base = load_standard("aashto_2018")
    for v in range(15, 85, 5):
        assert s.lookup("stopping_sight_distance_ft", v).value == base.lookup("stopping_sight_distance_ft", v).value
    em = s.param("emax_default")
    assert em.value == 0.08 and em.citation.verified and em.citation.status == "published"
    assert s.param("min_grade_pct").value == 0.5
    assert s.param("k_drainage_review").value == 167
    # inherited AASHTO values carry their own verification status
    assert s.lookup("crest_k_ssd", 50).citation.verified
    assert not s.param("spiral_p_min_ft").citation.verified


def test_ncdot_ssd_on_grade_table():
    s = load_standard("ncdot")
    assert s.lookup_grade("stopping_sight_distance_on_grade_ft", 50, 0).value == 425
    assert s.lookup_grade("stopping_sight_distance_on_grade_ft", 50, -6).value == 474
    assert s.lookup_grade("stopping_sight_distance_on_grade_ft", 60, 9).value == 495
    v = s.lookup_grade("stopping_sight_distance_on_grade_ft", 50, -4.5)
    assert v.interpolated and v.value == pytest.approx((446 + 474) / 2)
    # each row: level column matches the level table, downgrades >= level
    for spd, row in s.grade_tables["stopping_sight_distance_on_grade_ft"]["values"].items():
        assert row[3] == s.lookup("stopping_sight_distance_ft", spd).value
        assert row[0] >= row[1] >= row[2] >= row[3]
    with pytest.raises(KeyError):
        s.lookup_grade("stopping_sight_distance_on_grade_ft", 50, -10)


def test_ncdot_ssd_on_grade_matches_aashto_equation():
    """RDM Table 3-1 grade columns come from GB Eq. 3-3; check within rounding."""
    from roadway_engine.checks.formulas import ssd_on_grade

    s = load_standard("ncdot")
    t = s.grade_tables["stopping_sight_distance_on_grade_ft"]
    for spd, row in t["values"].items():
        for g, val in zip(t["grades"], row):
            if g == 0 or (spd, g) == (30, 3):
                continue  # level column is rounded up to 5 ft; 30 mph +3% is printed as 200 (equation ~190)
            assert abs(val - ssd_on_grade(spd, g / 100)) < 1.5, (spd, g)


def test_ncdot_facility_types():
    s = load_standard("ncdot")
    f, cit = s.facility("urban_collector_50mph_or_less")
    assert f["emax_allowed"] == [0.04] and "Table 3-5" in cit.ref
    assert s.facility("interstate_freeway")[0]["spirals"] == "required"
    assert s.facility("curb_and_gutter")[0]["spirals"] == "prohibited"
    with pytest.raises(KeyError):
        s.facility("spaceport")


def test_ncdot_nov_2026_local_road_note():
    s = load_standard("ncdot")
    f, _ = s.facility("local_road")
    assert f["emax_allowed"] == [0.04, 0.06, 0.08]
    assert "November 2026" in s.sources["NCDOT_RDM"]["title"]


def test_gb2018_relative_gradients():
    """GB 2018 p. 3-62 as reproduced by Iowa DM Table 2B.2 and TxDOT RDM Table 4-8."""
    s = load_standard("aashto_2018")
    expected = {15: 0.89, 20: 0.80, 25: 0.73, 30: 0.67, 35: 0.62, 40: 0.57, 45: 0.53}
    expected.update({v: 0.50 for v in range(50, 85, 5)})
    for v, g in expected.items():
        assert s.lookup("max_relative_gradient_percent", v).value == g


def test_confirmation_shown_in_label():
    s = load_standard("aashto_2018")
    lbl = s.lookup("sag_k_ssd", 50).citation.label()
    assert "confirmed by TxDOT Roadway Design Manual Section 4.8.2" in lbl
    assert "unverified" not in lbl
    assert "unverified" in s.param("spiral_c_ft_s3").citation.label()
