"""Basic circuit calculators: Ohm's law, power wheel, dividers, LED, dB, RMS."""
from __future__ import annotations

import math
from pathlib import Path

from eec.core.registry import Calculator, FieldSpec
from eec.lib import units
from eec.lib.calc import CalcOut, CalcStep
from eec.disciplines.electronics.tables import e_series as _es

SQRT2 = math.sqrt(2.0)
fmt = units.format_eng


def _asset(name: str) -> str:
    return str(Path(__file__).resolve().parent.parent / "assets" / name)


def _s(label, formula, result):
    return CalcStep(label=label, formula=formula, result=result)


def _plain(value: float) -> str:
    return f"{value:.6g}"


# --------------------------------------------------------------------------
# Ohm's law (solve any missing of V / I / R)
# --------------------------------------------------------------------------
def _ohm_compute(values):
    v, i, r = values.get("V"), values.get("I"), values.get("R")
    if sum(x is not None for x in (v, i, r)) != 2:
        raise ValueError("Enter exactly two of Voltage, Current and Resistance.")

    if v is None:
        v = i * r
        sym, unit, formula = "V", "V", "V = I × R"
        numeric = f"{fmt(i, 'A')} × {fmt(r, 'Ω')}"
    elif i is None:
        i = v / r
        sym, unit, formula = "I", "A", "I = V ÷ R"
        numeric = f"{fmt(v, 'V')} ÷ {fmt(r, 'Ω')}"
    else:
        r = v / i
        sym, unit, formula = "R", "Ω", "R = V ÷ I"
        numeric = f"{fmt(v, 'V')} ÷ {fmt(i, 'A')}"

    value = {"V": v, "I": i, "R": r}[sym]
    steps = [
        _s("Formula", formula, ""),
        _s("Solve", f"{sym} = {numeric}", fmt(value, unit)),
    ]
    notes = [f"V = {fmt(v, 'V')}", f"I = {fmt(i, 'A')}", f"R = {fmt(r, 'Ω')}"]
    return CalcOut(primary=f"{sym} = {fmt(value, unit)}", steps=steps, notes=notes)


ohm_law = Calculator(
    "ohm_law", "Ohm's law (V, I, R)", "circuit",
    "Solve for the missing value when any two of voltage, current, "
    "and resistance are known.",
    fields=[
        FieldSpec("V", "Voltage", unit="V"),
        FieldSpec("I", "Current", unit="A"),
        FieldSpec("R", "Resistance", unit="Ω"),
    ],
    compute=_ohm_compute,
)


# --------------------------------------------------------------------------
# Power / Ohm wheel (any two of V, I, R, P)
# --------------------------------------------------------------------------
def _power_compute(values):
    v = values.get("V")
    i = values.get("I")
    r = values.get("R")
    p = values.get("P")
    known = sum(x is not None for x in (v, i, r, p))
    if known != 2:
        raise ValueError("Enter exactly two of V, I, R and P.")

    derived = []  # (symbol, unit, formula, numeric_string, result_value)

    def add(symbol, unit, formula, numeric, value):
        derived.append((symbol, unit, formula, numeric, value))

    if v is not None and i is not None:
        if r is None:
            r = v / i
            add("R", "Ω", "R = V ÷ I", f"{fmt(v, 'V')} ÷ {fmt(i, 'A')}", r)
        if p is None:
            p = v * i
            add("P", "W", "P = V × I", f"{fmt(v, 'V')} × {fmt(i, 'A')}", p)
    elif v is not None and r is not None:
        if i is None:
            i = v / r
            add("I", "A", "I = V ÷ R", f"{fmt(v, 'V')} ÷ {fmt(r, 'Ω')}", i)
        if p is None:
            p = v * v / r
            add("P", "W", "P = V² ÷ R", f"{fmt(v, 'V')}² ÷ {fmt(r, 'Ω')}", p)
    elif v is not None and p is not None:
        if i is None:
            i = p / v
            add("I", "A", "I = P ÷ V", f"{fmt(p, 'W')} ÷ {fmt(v, 'V')}", i)
        if r is None:
            r = v * v / p
            add("R", "Ω", "R = V² ÷ P", f"{fmt(v, 'V')}² ÷ {fmt(p, 'W')}", r)
    elif i is not None and r is not None:
        if v is None:
            v = i * r
            add("V", "V", "V = I × R", f"{fmt(i, 'A')} × {fmt(r, 'Ω')}", v)
        if p is None:
            p = i * i * r
            add("P", "W", "P = I² × R", f"{fmt(i, 'A')}² × {fmt(r, 'Ω')}", p)
    elif i is not None and p is not None:
        if v is None:
            v = p / i
            add("V", "V", "V = P ÷ I", f"{fmt(p, 'W')} ÷ {fmt(i, 'A')}", v)
        if r is None:
            r = p / (i * i)
            add("R", "Ω", "R = P ÷ I²", f"{fmt(p, 'W')} ÷ {fmt(i, 'A')}²", r)
    else:  # R and P known
        v = math.sqrt(p * r)
        i = math.sqrt(p / r)
        add("V", "V", "V = √(P × R)", f"√({fmt(p, 'W')} × {fmt(r, 'Ω')})", v)
        add("I", "A", "I = √(P ÷ R)", f"√({fmt(p, 'W')} ÷ {fmt(r, 'Ω')})", i)

    steps = []
    for symbol, unit, formula, num, val in derived:
        steps.append(_s("Formula", formula, ""))
        steps.append(_s("Solve", f"{symbol} = {num}", fmt(val, unit)))
    notes = [
        f"V = {fmt(v, 'V')}", f"I = {fmt(i, 'A')}",
        f"R = {fmt(r, 'Ω')}", f"P = {fmt(p, 'W')}",
    ]
    first = derived[0]
    return CalcOut(
        primary=f"{first[0]} = {fmt(first[4], first[1])}",
        steps=steps, notes=notes,
    )


power_wheel = Calculator(
    "power_wheel", "Power / Ohm wheel", "circuit",
    "Given any two of voltage, current, resistance, and power, "
    "compute the remaining two.",
    fields=[
        FieldSpec("V", "Voltage", unit="V"),
        FieldSpec("I", "Current", unit="A"),
        FieldSpec("R", "Resistance", unit="Ω"),
        FieldSpec("P", "Power", unit="W"),
    ],
    compute=_power_compute,
)


# --------------------------------------------------------------------------
# Voltage divider
# --------------------------------------------------------------------------
def _divider_compute(values):
    vin = values["Vin"]
    r1 = values["R1"]
    r2 = values["R2"]
    if r1 <= 0 or r2 <= 0:
        raise ValueError("Resistors must be positive.")
    series = r1 + r2
    vout = vin * r2 / series
    ratio = r2 / series
    current = vin / series
    steps = [
        _s("Total resistance", "R = R1 + R2", fmt(series, "Ω")),
        _s("Output", "Vout = Vin × R2 ÷ (R1 + R2)",
           f"{fmt(vin, 'V')} × {fmt(r2, 'Ω')} ÷ {fmt(series, 'Ω')}"),
        _s("Divider ratio", "Vout/Vin = R2 ÷ (R1 + R2)", f"{ratio:.4f}"),
        _s("Divider current", "I = Vin ÷ (R1 + R2)", fmt(current, "A")),
    ]
    notes = [
        "For an unloaded divider. A load in parallel with R2 lowers Vout — "
        "treat it as R2 ∥ Rload first."
    ]
    return CalcOut(primary=fmt(vout, "V"), steps=steps, notes=notes)


divider = Calculator(
    "divider", "Voltage divider", "circuit",
    "Unloaded resistive divider output voltage.",
    fields=[
        FieldSpec("Vin", "Input voltage", unit="V", required=True),
        FieldSpec("R1", "Upper resistor (R1)", unit="Ω", required=True),
        FieldSpec("R2", "Lower resistor (R2)", unit="Ω", required=True),
    ],
    compute=_divider_compute,
    diagram=_asset("divider.svg"),
)


# --------------------------------------------------------------------------
# LED series resistor
# --------------------------------------------------------------------------
def _led_compute(values):
    vs = values["Vs"]
    vf = values["Vf"]
    current = values["I"]
    if vf >= vs:
        raise ValueError("LED forward voltage must be lower than the supply.")
    vr = vs - vf
    r = vr / current
    power = current * current * r

    nearest_e12 = _es.nearest(r, "E12")
    nearest_e24 = _es.nearest(r, "E24")

    def recommend(p):
        for rating in (0.25, 0.5, 1.0, 2.0, 5.0, 10.0):
            if p < rating:
                return rating
        return 10.0

    steps = [
        _s("Voltage across resistor", "Vr = Vs − Vf", f"{fmt(vs, 'V')} − {fmt(vf, 'V')}"),
        _s("Series resistor", "R = Vr ÷ I", f"{fmt(vr, 'V')} ÷ {fmt(current, 'A')}"),
        _s("Resistor power", "P = I² × R", fmt(power, "W")),
    ]
    notes = [
        f"Nearest E12: {fmt(nearest_e12, 'Ω')}   ·   nearest E24: {fmt(nearest_e24, 'Ω')}",
        f"Use a resistor rated ≥ {recommend(power):g} W (≥ 2× the dissipation).",
    ]
    return CalcOut(primary=fmt(r, "Ω"), steps=steps, notes=notes)


led_resistor = Calculator(
    "led_resistor", "LED series resistor", "circuit",
    "Pick the series resistor for an LED, with nearest standard values.",
    fields=[
        FieldSpec("Vs", "Supply voltage", unit="V", required=True),
        FieldSpec("Vf", "LED forward voltage", unit="V", required=True, default="2.0"),
        FieldSpec("I", "LED current", unit="A", required=True, default="20m"),
    ],
    compute=_led_compute,
    diagram=_asset("led.svg"),
)


# --------------------------------------------------------------------------
# Decibels <-> ratio
# --------------------------------------------------------------------------
def _decibel_compute(values):
    mode = values["mode"]
    value = values["value"]
    if mode == "db_v":
        ratio = 10 ** (value / 20.0)
        steps = [
            _s("Voltage gain", "G = 10^(dB ÷ 20)", f"10^({value:g} ÷ 20)"),
            _s("Result", "", f"G = {_plain(ratio)} (V/V)"),
        ]
        return CalcOut(primary=f"G = {_plain(ratio)}", steps=steps,
                       notes=["3 dB ≈ 1.41× voltage, 6 dB ≈ 2× voltage."])
    if mode == "db_p":
        ratio = 10 ** (value / 10.0)
        steps = [
            _s("Power gain", "G = 10^(dB ÷ 10)", f"10^({value:g} ÷ 10)"),
            _s("Result", "", f"G = {_plain(ratio)} (W/W)"),
        ]
        return CalcOut(primary=f"G = {_plain(ratio)}", steps=steps,
                       notes=["3 dB ≈ 2× power, 10 dB = 10× power."])
    if value <= 0:
        raise ValueError("Ratio must be positive.")
    if mode == "v_db":
        db = 20 * math.log10(value)
        steps = [
            _s("Voltage ratio → dB", "dB = 20·log10(G)", f"20·log10({value:g})"),
            _s("Result", "", f"{db:.3f} dB"),
        ]
    else:
        db = 10 * math.log10(value)
        steps = [
            _s("Power ratio → dB", "dB = 10·log10(G)", f"10·log10({value:g})"),
            _s("Result", "", f"{db:.3f} dB"),
        ]
    return CalcOut(primary=f"{db:.3f} dB", steps=steps)


decibels = Calculator(
    "decibels", "Decibels ↔ ratio", "circuit",
    "Convert between dB and linear voltage/power ratios.",
    fields=[
        FieldSpec("value", "Value", unit="", required=True, default="3"),
        FieldSpec("mode", "Convert", kind="choice", default="db_v", choices=[
            ("dB → voltage ratio", "db_v"),
            ("dB → power ratio", "db_p"),
            ("Voltage ratio → dB", "v_db"),
            ("Power ratio → dB", "p_db"),
        ]),
    ],
    compute=_decibel_compute,
)


# --------------------------------------------------------------------------
# Sine RMS / peak
# --------------------------------------------------------------------------
def _rms_compute(values):
    mode = values["mode"]
    given = values["value"]
    if mode == "rms":
        rms = given
        peak = rms * SQRT2
        pp = 2 * peak
        known = "Vrms"
    elif mode == "peak":
        peak = given
        rms = peak / SQRT2
        pp = 2 * peak
        known = "Vpk"
    else:
        pp = given
        peak = pp / 2
        rms = peak / SQRT2
        known = "Vpp"
    steps = [
        _s("Given", "", f"{known} = {fmt(given, 'V')}"),
        _s("Peak", "Vpk = Vrms × √2", f"{fmt(rms, 'V')} × 1.414"),
        _s("Peak-to-peak", "Vpp = 2 × Vpk", f"2 × {fmt(peak, 'V')}"),
        _s("RMS", "Vrms = Vpk ÷ √2", f"{fmt(peak, 'V')} ÷ 1.414"),
    ]
    return CalcOut(
        primary=f"Vrms = {fmt(rms, 'V')} · Vpk = {fmt(peak, 'V')} · Vpp = {fmt(pp, 'V')}",
        steps=steps,
        notes=["Assumes a sine wave."],
    )


rms_peak = Calculator(
    "rms_peak", "Sine RMS / peak / peak-peak", "circuit",
    "Convert between RMS, peak and peak-to-peak for sine signals.",
    fields=[
        FieldSpec("value", "Value", unit="V", required=True, default="230"),
        FieldSpec("mode", "This value is", kind="choice", default="rms", choices=[
            ("RMS", "rms"), ("Peak", "peak"), ("Peak-to-peak", "pp"),
        ]),
    ],
    compute=_rms_compute,
)


TOOLS = [ohm_law, power_wheel, divider, led_resistor, decibels, rms_peak]
