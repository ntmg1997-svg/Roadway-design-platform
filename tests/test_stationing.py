import pytest

from roadway_engine.stationing import format_station, parse_station


def test_format():
    assert format_station(1234.5) == "12+34.50"
    assert format_station(0) == "0+00.00"
    assert format_station(99.999) == "1+00.00"
    assert format_station(-50) == "-0+50.00"


def test_parse_roundtrip():
    for v in [0.0, 12.34, 1234.56, 100000.01]:
        assert parse_station(format_station(v)) == pytest.approx(v)
    assert parse_station("10+00") == 1000
    assert parse_station(250) == 250


def test_parse_bad():
    with pytest.raises(ValueError):
        parse_station("12+150")
    with pytest.raises(ValueError):
        parse_station("abc")
