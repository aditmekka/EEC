"""Unit tests for engineering-number parsing/formatting."""
import pytest

from eec.lib import units


@pytest.mark.parametrize("text,expected", [
    ("4.7k", 4700.0),
    ("100n", 1e-7),
    ("2.2u", 2.2e-6),
    ("2.2μ", 2.2e-6),
    ("1M", 1e6),
    ("1e3", 1000.0),
    ("1500", 1500.0),
    ("2.2 kΩ", 2200.0),   # trailing unit text ignored after prefix
    ("-10m", -0.01),
    (" .5u", 5e-7),
])
def test_parse_eng(text, expected):
    assert units.parse_eng(text) == pytest.approx(expected)


@pytest.mark.parametrize("bad", ["abc", "4.7x", "", "k4", "1..2"])
def test_parse_eng_invalid(bad):
    with pytest.raises(ValueError):
        units.parse_eng(bad)


@pytest.mark.parametrize("value,unit,expected", [
    (4700, "Ω", "4.70 kΩ"),
    (0.0255, "A", "25.5 mA"),
    (12, "V", "12.0 V"),
    (1500, "Ω", "1.50 kΩ"),
    (0.0, "V", "0 V"),
    (1000000.0, "Ω", "1.00 MΩ"),
])
def test_format_eng(value, unit, expected):
    assert units.format_eng(value, unit) == expected
