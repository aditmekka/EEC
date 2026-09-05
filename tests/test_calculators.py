"""Known-answer tests for the pure calculator compute functions."""
import pytest

from eec.disciplines.electronics.calculators import circuit, opamp, passive
from eec.disciplines.electronics.tables import resistor_codes as rc


def _tool(module, tool_id):
    return next(t for t in module.TOOLS if t.id == tool_id)


# --- Circuit basics -------------------------------------------------------
def test_ohm_solve_current():
    out = _tool(circuit, "ohm_law").compute({"V": 12, "I": None, "R": 470})
    assert out.primary == "I = 25.5 mA"


def test_power_wheel_derives_i_and_p():
    out = _tool(circuit, "power_wheel").compute(
        {"V": 12, "I": None, "R": 470, "P": None})
    assert out.primary == "I = 25.5 mA"


def test_voltage_divider():
    out = _tool(circuit, "divider").compute({"Vin": 12, "R1": 470, "R2": 1000})
    assert out.primary == "8.16 V"


def test_led_resistor():
    out = _tool(circuit, "led_resistor").compute(
        {"Vs": 12, "Vf": 2, "I": 0.02})
    assert out.primary == "500 Ω"


def test_decibel_voltage():
    out = _tool(circuit, "decibels").compute({"mode": "db_v", "value": 20})
    assert out.primary == "G = 10"


def test_rms_peak():
    out = _tool(circuit, "rms_peak").compute({"mode": "rms", "value": 230})
    assert "Vrms = 230 V" in out.primary


def test_invalid_input_raises_value_error():
    with pytest.raises(ValueError):
        _tool(circuit, "ohm_law").compute({"V": 12, "I": 0.01, "R": 470})


# --- Passive networks -----------------------------------------------------
def test_resistors_series_parallel():
    values = {f"R{i}": (100 if i in (1, 2) else None) for i in range(1, 7)}
    out = _tool(passive, "resistors_sp").compute(values)
    assert out.primary == "Rs = 200 Ω · Rp = 50.0 Ω"


def test_rc_cutoff():
    out = _tool(passive, "rc_circuit").compute({"R": 1000, "C": 1e-7})
    assert out.primary == "1.59 kHz"


def test_lc_resonance():
    out = _tool(passive, "lc_resonant").compute({"L": 100e-6, "C": 100e-12})
    assert out.primary == "1.59 MHz"


# --- Op-amps / filters ----------------------------------------------------
def test_non_inverting_with_vin():
    out = _tool(opamp, "opamp_noninverting").compute(
        {"R1": 1000, "R2": 9000, "Vin": 1.0})
    assert out.primary == "10.0 V"


def test_inverting_with_vin():
    out = _tool(opamp, "opamp_inverting").compute(
        {"R1": 1000, "R2": 9000, "Vin": 1.0})
    assert out.primary == "-9.00 V"


def test_summing_single_input():
    out = _tool(opamp, "opamp_summing").compute(
        {"V1": 1.0, "R1": 10000, "V2": None, "R2": None,
         "V3": None, "R3": None, "Rf": 10000})
    assert out.primary == "-1.00 V"


def test_sallenkey_standard_values():
    out = _tool(opamp, "sallenkey_lp").compute({"fc": 1000, "C": 1e-7})
    assert out.primary == "1.58 kΩ"


# --- Resistor codes -------------------------------------------------------
def test_color_decode_4_band():
    assert rc.decode_color_bands(["brown", "black", "red", "gold"]) == (1000.0, 5, None)


def test_color_decode_5_band():
    assert rc.decode_color_bands(
        ["brown", "black", "black", "black", "brown"]) == (100.0, 1, None)


def test_color_encode_470():
    assert rc.encode_color_bands(470, tolerance=5, band_count=4) == \
        ["yellow", "violet", "brown", "gold"]


def test_color_round_trip():
    colors = rc.encode_color_bands(47000, tolerance=1, band_count=5)
    value, tolerance, _ = rc.decode_color_bands(colors)
    assert value == 47000.0
    assert tolerance == 1


def test_smd_3_digit():
    assert rc.decode_smd("473") == 47000.0


def test_smd_4_digit():
    assert rc.decode_smd("4701") == 4700.0


def test_smd_decimal():
    assert rc.decode_smd("4R7") == 4.7
    assert rc.decode_smd("R47") == 0.47


def test_smd_eia96():
    assert rc.decode_smd("01C") == 10000.0
    assert rc.decode_smd("10A") == 124.0


def test_smd_invalid():
    with pytest.raises(ValueError):
        rc.decode_smd("ZZ")
