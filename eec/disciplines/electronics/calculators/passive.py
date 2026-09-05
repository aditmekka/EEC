"""Passive network calculators: R networks, RC/RL, LC resonance."""
from __future__ import annotations

import math
from pathlib import Path

from eec.core.registry import Calculator, FieldSpec
from eec.lib import units
from eec.lib.calc import CalcOut, CalcStep

fmt = units.format_eng


def _asset(name: str) -> str:
    return str(Path(__file__).resolve().parent.parent / "assets" / name)


def _s(label, formula, result):
    return CalcStep(label=label, formula=formula, result=result)


# --------------------------------------------------------------------------
# Resistors in series / parallel
# --------------------------------------------------------------------------
def _resistors_compute(values):
    resistances = [values[f"R{i}"] for i in range(1, 7) if values.get(f"R{i}") is not None]
    if not resistances:
        raise ValueError("Enter at least one resistance.")
    series = sum(resistances)
    if len(resistances) == 1:
        parallel = resistances[0]
    else:
        parallel = 1.0 / sum(1.0 / r for r in resistances)

    steps = [
        _s("Series equivalent", "Rs = R1 + R2 + …", fmt(series, "Ω")),
    ]
    if len(resistances) == 2:
        r1, r2 = resistances
        steps.append(_s("Parallel equivalent", "Rp = (R1 × R2) ÷ (R1 + R2)",
                        f"({fmt(r1, 'Ω')} × {fmt(r2, 'Ω')}) ÷ "
                        f"({fmt(r1, 'Ω')} + {fmt(r2, 'Ω')})"))
    else:
        terms = " + ".join(f"1÷{fmt(r, 'Ω')}" for r in resistances)
        steps.append(_s("Parallel equivalent", "1/Rp = Σ 1/Rn", f"1/Rp = {terms}"))

    notes = []
    if len(set(resistances)) == 1:
        notes.append(
            f"All {len(resistances)} equal ({fmt(resistances[0], 'Ω')}): "
            f"Req = R/n = {fmt(resistances[0] / len(resistances), 'Ω')}"
        )
    return CalcOut(
        primary=f"Rs = {fmt(series, 'Ω')} · Rp = {fmt(parallel, 'Ω')}",
        steps=steps, notes=notes,
    )


resistors_sp = Calculator(
    "resistors_sp", "Resistors — series & parallel", "passive",
    "Combine up to six resistors and get both series and parallel equivalents.",
    fields=[
        FieldSpec("R1", "R1", unit="Ω", default="100"),
        FieldSpec("R2", "R2", unit="Ω", default="100"),
        FieldSpec("R3", "R3", unit="Ω"),
        FieldSpec("R4", "R4", unit="Ω"),
        FieldSpec("R5", "R5", unit="Ω"),
        FieldSpec("R6", "R6", unit="Ω"),
    ],
    compute=_resistors_compute,
)


# --------------------------------------------------------------------------
# RC time constant & cutoff
# --------------------------------------------------------------------------
def _rc_compute(values):
    r = values["R"]
    c = values["C"]
    if r <= 0 or c <= 0:
        raise ValueError("R and C must be positive.")
    tau = r * c
    fc = 1.0 / (2 * math.pi * tau)
    steps = [
        _s("Time constant", "τ = R × C", f"{fmt(r, 'Ω')} × {fmt(c, 'F')}"),
        _s("Cutoff frequency", "fc = 1 ÷ (2π·τ)", f"1 ÷ (2π × {fmt(tau, 's')})"),
    ]
    return CalcOut(primary=fmt(fc, "Hz"), steps=steps,
                   notes=["At fc the response is −3 dB (70.7%)."])


rc_circuit = Calculator(
    "rc_circuit", "RC time constant & cutoff", "passive",
    "Time constant τ = R·C and cutoff frequency fc = 1/(2πRC).",
    fields=[
        FieldSpec("R", "Resistance", unit="Ω", required=True, default="1k"),
        FieldSpec("C", "Capacitance", unit="F", required=True, default="100n"),
    ],
    compute=_rc_compute,
    diagram=_asset("rc.svg"),
)


# --------------------------------------------------------------------------
# RL cutoff
# --------------------------------------------------------------------------
def _rl_compute(values):
    r = values["R"]
    l = values["L"]
    if r <= 0 or l <= 0:
        raise ValueError("R and L must be positive.")
    fc = r / (2 * math.pi * l)
    steps = [
        _s("Cutoff frequency", "fc = R ÷ (2π·L)",
           f"{fmt(r, 'Ω')} ÷ (2π × {fmt(l, 'H')})"),
    ]
    return CalcOut(primary=fmt(fc, "Hz"), steps=steps,
                   notes=["At fc the response is −3 dB."])


rl_circuit = Calculator(
    "rl_circuit", "RL cutoff frequency", "passive",
    "Cutoff frequency of a series R-L network, fc = R/(2πL).",
    fields=[
        FieldSpec("R", "Resistance", unit="Ω", required=True, default="100"),
        FieldSpec("L", "Inductance", unit="H", required=True, default="10m"),
    ],
    compute=_rl_compute,
    diagram=_asset("rl.svg"),
)


# --------------------------------------------------------------------------
# LC resonance
# --------------------------------------------------------------------------
def _lc_compute(values):
    l = values["L"]
    c = values["C"]
    if l <= 0 or c <= 0:
        raise ValueError("L and C must be positive.")
    f0 = 1.0 / (2 * math.pi * math.sqrt(l * c))
    z0 = math.sqrt(l / c)
    steps = [
        _s("Resonant frequency", "f0 = 1 ÷ (2π·√(L·C))",
           f"1 ÷ (2π × √({fmt(l, 'H')} × {fmt(c, 'F')}))"),
        _s("Characteristic impedance", "Z0 = √(L ÷ C)", fmt(z0, "Ω")),
    ]
    return CalcOut(primary=fmt(f0, "Hz"), steps=steps,
                   notes=["At resonance XL = XC = Z0."])


lc_resonant = Calculator(
    "lc_resonant", "LC resonance", "passive",
    "Resonant frequency and characteristic impedance of an LC tank.",
    fields=[
        FieldSpec("L", "Inductance", unit="H", required=True, default="100u"),
        FieldSpec("C", "Capacitance", unit="F", required=True, default="100p"),
    ],
    compute=_lc_compute,
    diagram=_asset("lc.svg"),
)


TOOLS = [resistors_sp, rc_circuit, rl_circuit, lc_resonant]
