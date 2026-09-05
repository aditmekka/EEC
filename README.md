# EEC — Engineering Companion

A modular desktop toolkit for engineering work, built with **PySide6 (Qt)**.

The app is structured around *disciplines*. Each discipline is a self-contained
package that registers its own **calculators**, **reference tools**, and
**design guides** into a central registry. The whole UI — sidebar, home page,
forms — is generated from that registry, so adding new capabilities rarely
means touching shell code.

## First discipline: Electronics

- **Calculators** — Ohm's law / power wheel, voltage divider, LED resistor,
  dB ↔ ratio, sine RMS/peak; resistors series/parallel, RC/RL/LC; op-amp gain
  configurations; Sallen-Key low-pass design with standard E-series values.
- **Reference tables** — E-series preferred values (E6–E96), resistor
  color-code and SMD-code tools.
- **Design guides** — passive components, op-amp topologies, filter notes.

Planned next: mechanical, electrical power, and control-systems disciplines.

## Run it

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt   # Windows
.venv\Scripts\python main.py
```

## Tests

```bash
.venv\Scripts\python -m pytest -q
```

## Adding a new calculator (the fast path)

1. In a calculator module (e.g. `eec/disciplines/electronics/calculators/`),
   build a `Calculator(id, title, category, description, fields=[...],
   compute=fn)` where `compute(values) -> CalcOut` is pure Python.
2. Append it to that module's `TOOLS` list.
3. Done — the app auto-generates the input form, validation, SI-unit parsing,
   and the formula/result panel.

Adding a new discipline: create a package exposing `register(reg)` and list it
in `eec/disciplines/__init__.py`.

## Layout

```
main.py                      entry point
eec/
  core/registry.py           Tool/Calculator/ReferenceTool/Guide + ToolRegistry
  disciplines/               one package per discipline (electronics now)
  ui/                        shell + generic widgets generated from the registry
tests/                       pytest suite (pure logic + headless UI smoke)
```
