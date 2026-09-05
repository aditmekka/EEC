"""Tests for the E-series preferred-value data and helpers."""
import pytest

from eec.disciplines.electronics.tables import e_series as es


@pytest.mark.parametrize("name,count", [
    ("E6", 6), ("E12", 12), ("E24", 24), ("E48", 48), ("E96", 96),
])
def test_series_sizes(name, count):
    assert len(es.E_SERIES[name]) == count


def test_mantissas_normalized():
    assert es.mantissas("E12")[0] == pytest.approx(1.0)
    assert es.mantissas("E96")[-1] == pytest.approx(9.76)
    assert all(1.0 <= m < 10.0 for m in es.mantissas("E96"))


def test_values_for_decade():
    values = es.values_for_decade("E12", 3)  # 1k decade
    assert len(values) == 12
    assert values[0] == pytest.approx(1000.0)
    assert values[-1] == pytest.approx(8200.0)


def test_nearest_e24():
    assert es.nearest(500, "E24") == pytest.approx(510.0)


def test_nearest_e12():
    assert es.nearest(500, "E12") == pytest.approx(470.0)


def test_nearest_across_decade():
    assert es.nearest(95, "E12") == pytest.approx(100.0)


def test_label():
    assert es.label(4700) == "4.70 kΩ"


def test_tolerances_present():
    assert es.TOLERANCE["E96"] == 1
    assert es.TOLERANCE["E24"] == 5
