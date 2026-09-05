"""Op-amp configuration calculators and an active (Sallen-Key) filter."""
from __future__ import annotations

import math
from pathlib import Path

from eec.core.registry import Calculator, FieldSpec
from eec.lib import units
from eec.lib.calc import CalcOut, CalcStep
from eec.disciplines.electronics.tables import e_series as _es

fmt = units.format_eng


def _asset(name: str) -> str:
    return str(Path(__file__).resolve().parent.parent / "assets" / name)


def _s(label, formula, result):
    return CalcStep(label=label, formula=formula, result=result)


def _gain_db(gain: float) -> str:
    return f"{20 * math.log10(abs(gain)):.3f} dB"


# --------------------------------------------------------------------------
# Non-inverting amplifier
# --------------------------------------------------------------------------
def _noninverting_compute(values):
    r1 = values["R1"]
    r2 = values["R2"]
    vin = values.get("Vin")
    if r1 <= 0:
        raise ValueError("R1 must be positive.")
    gain = 1.0 + r2 / r1
    steps = [
        _s("Gain", "G = 1 + R2/R1", f"1 + {fmt(r2, 'Ω')} ÷ {fmt(r1, 'Ω')}"),
        _s("Gain in dB", "GdB = 20·log10(G)", _gain_db(gain)),
    ]
    if vin is not None:
        vout = gain * vin
        steps.append(_s("Output", "Vout = G × Vin", f"{gain:.4g} × {fmt(vin, 'V')}"))
        primary = fmt(vout, "V")
    else:
        primary = f"{gain:.4g} V/V"
    return CalcOut(primary=primary, steps=steps,
                   notes=["Output cannot exceed the supply rails."])


noninverting = Calculator(
    "opamp_noninverting", "Non-inverting gain", "opamp",
    "Gain of a non-inverting amplifier: G = 1 + R2/R1.",
    fields=[
        FieldSpec("R1", "R1 (to ground)", unit="Ω", required=True, default="1k"),
        FieldSpec("R2", "R2 (feedback)", unit="Ω", required=True, default="9k"),
        FieldSpec("Vin", "Input voltage (optional)", unit="V"),
    ],
    compute=_noninverting_compute,
    diagram=_asset("opamp_noninverting.svg"),
)


# --------------------------------------------------------------------------
# Inverting amplifier
# --------------------------------------------------------------------------
def _inverting_compute(values):
    r1 = values["R1"]
    r2 = values["R2"]
    vin = values.get("Vin")
    if r1 <= 0:
        raise ValueError("R1 must be positive.")
    gain = -r2 / r1
    steps = [
        _s("Gain", "G = −R2/R1", f"−{fmt(r2, 'Ω')} ÷ {fmt(r1, 'Ω')}"),
        _s("Gain in dB", "GdB = 20·log10(|G|)", _gain_db(gain)),
    ]
    if vin is not None:
        vout = gain * vin
        steps.append(_s("Output", "Vout = G × Vin", f"{gain:.4g} × {fmt(vin, 'V')}"))
        primary = fmt(vout, "V")
    else:
        primary = f"{gain:.4g} V/V"
    return CalcOut(primary=primary, steps=steps,
                   notes=["Inverting stage adds 180° phase shift."])


inverting = Calculator(
    "opamp_inverting", "Inverting gain", "opamp",
    "Gain of an inverting amplifier: G = −R2/R1.",
    fields=[
        FieldSpec("R1", "R1 (input)", unit="Ω", required=True, default="1k"),
        FieldSpec("R2", "R2 (feedback)", unit="Ω", required=True, default="10k"),
        FieldSpec("Vin", "Input voltage (optional)", unit="V"),
    ],
    compute=_inverting_compute,
    diagram=_asset("opamp_inverting.svg"),
)


# --------------------------------------------------------------------------
# Differential amplifier
# --------------------------------------------------------------------------
def _differential_compute(values):
    v1 = values["V1"]
    v2 = values["V2"]
    r1 = values["R1"]
    r2 = values["R2"]
    if r1 <= 0:
        raise ValueError("R1 must be positive.")
    gain = r2 / r1
    diff = v2 - v1
    vout = gain * diff
    steps = [
        _s("Differential gain", "G = R2/R1", f"{fmt(r2, 'Ω')} ÷ {fmt(r1, 'Ω')}"),
        _s("Difference", "V2 − V1", f"{fmt(v2, 'V')} − {fmt(v1, 'V')}"),
        _s("Output", "Vout = (R2/R1)·(V2 − V1)",
           f"{gain:.4g} × {fmt(diff, 'V')}"),
    ]
    return CalcOut(primary=fmt(vout, "V"), steps=steps,
                   notes=["Assumes a matched 4-resistor diff amp "
                          "(R3 = R1, R4 = R2)."])


differential = Calculator(
    "opamp_differential", "Differential amplifier", "opamp",
    "Difference amplifier output with matched resistors.",
    fields=[
        FieldSpec("V1", "Input V1 (−)", unit="V", required=True, default="2"),
        FieldSpec("V2", "Input V2 (+)", unit="V", required=True, default="3"),
        FieldSpec("R1", "R1 (gain set)", unit="Ω", required=True, default="10k"),
        FieldSpec("R2", "R2 (feedback)", unit="Ω", required=True, default="10k"),
    ],
    compute=_differential_compute,
    diagram=_asset("opamp_differential.svg"),
)


# --------------------------------------------------------------------------
# Summing (inverting) amplifier
# --------------------------------------------------------------------------
def _summing_compute(values):
    rf = values["Rf"]
    terms = []
    for i in range(1, 4):
        vin = values.get(f"V{i}")
        if vin is not None:
            r_in = values.get(f"R{i}")
            if not r_in:
                raise ValueError(f"R{i} is required when V{i} is provided.")
            if r_in <= 0:
                raise ValueError(f"R{i} must be positive.")
            terms.append((vin, r_in))
    if not terms:
        raise ValueError("Provide at least one input (V1/V2/V3).")
    total = sum(v / r for v, r in terms)
    vout = -rf * total
    steps = [
        _s("Input currents", "I = Vn/Rn",
           "  ".join(f"{fmt(v, 'V')}÷{fmt(r, 'Ω')}" for v, r in terms)),
        _s("Output", "Vout = −Rf · Σ(Vn/Rn)", f"−{fmt(rf, 'Ω')} × ({total:.6g} A)"),
    ]
    return CalcOut(primary=fmt(vout, "V"), steps=steps,
                   notes=["Output is inverted (180°)."])


summing = Calculator(
    "opamp_summing", "Summing amplifier", "opamp",
    "Inverting summing amplifier with up to three inputs.",
    fields=[
        FieldSpec("V1", "Input V1", unit="V", required=True, default="1"),
        FieldSpec("R1", "R1", unit="Ω", required=True, default="10k"),
        FieldSpec("V2", "Input V2", unit="V"),
        FieldSpec("R2", "R2", unit="Ω"),
        FieldSpec("V3", "Input V3", unit="V"),
        FieldSpec("R3", "R3", unit="Ω"),
        FieldSpec("Rf", "Feedback Rf", unit="Ω", required=True, default="10k"),
    ],
    compute=_summing_compute,
    diagram=_asset("opamp_summing.svg"),
)


# --------------------------------------------------------------------------
# Sallen-Key low-pass (Butterworth)
# --------------------------------------------------------------------------
def _sallenkey_lp_compute(values):
    fc = values["fc"]
    c = values["C"]
    if fc <= 0 or c <= 0:
        raise ValueError("fc and C must be positive.")
    r_ideal = 1.0 / (2 * math.pi * fc * c)
    r_sel = _es.nearest(r_ideal, "E96")
    actual_fc = 1.0 / (2 * math.pi * r_sel * c)
    rg = r_sel
    rf = _es.nearest(0.586 * rg, "E96")

    steps = [
        _s("Equal components", "C1 = C2 = C, R1 = R2 = R",
           f"C = {fmt(c, 'F')}"),
        _s("Ideal R", "R = 1 ÷ (2π·fc·C)",
           f"1 ÷ (2π × {fmt(fc, 'Hz')} × {fmt(c, 'F')})"),
        _s("Chosen E96 R", "closest preferred value", fmt(r_sel, "Ω")),
        _s("Actual cutoff", "fc = 1 ÷ (2π·R·C)", fmt(actual_fc, "Hz")),
        _s("Gain set", "G = 1.586 → Rf = 0.586·Rg",
           f"Rg = {fmt(rg, 'Ω')}, Rf = {fmt(rf, 'Ω')}"),
    ]
    return CalcOut(
        primary=fmt(r_sel, "Ω"),
        steps=steps,
        notes=[
            "Butterworth (Q = 0.707): R1 = R2 = R, C1 = C2 = C, "
            "gain K = 1.586 (Rf/Rg = 0.586).",
            "The chosen standard value gives the actual cutoff shown.",
        ],
    )


sallenkey_lp = Calculator(
    "sallenkey_lp", "Sallen-Key low-pass (Butterworth)", "filters",
    "Design a 2nd-order unity-gain Sallen-Key low-pass from fc and C, "
    "using standard E96 resistor values.",
    fields=[
        FieldSpec("fc", "Cutoff frequency", unit="Hz", required=True, default="1k"),
        FieldSpec("C", "Capacitance (both C1=C2)", unit="F", required=True, default="100n"),
    ],
    compute=_sallenkey_lp_compute,
    diagram=_asset("sallenkey_lp.svg"),
)


TOOLS = [noninverting, inverting, differential, summing, sallenkey_lp]
