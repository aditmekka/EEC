"""Electronics discipline: registers categories, calculators, tools and guides."""
from __future__ import annotations

from pathlib import Path

from eec.core.registry import Guide, ReferenceTool


def register(reg):
    disc = reg.discipline("electronics", "Electronics")
    for cat_id, cat_title in (
        ("circuit", "Circuit Basics"),
        ("passive", "Passive Networks"),
        ("opamp", "Op-Amp Circuits"),
        ("filters", "Filters"),
        ("tables", "Reference Tables"),
        ("guides", "Design Guides"),
    ):
        disc.category(cat_id, cat_title)

    # --- Declarative calculators (pure modules each export a TOOLS list) ---
    from eec.disciplines.electronics.calculators import circuit, opamp, passive

    for module in (circuit, passive, opamp):
        for tool in getattr(module, "TOOLS", ()):
            disc.add(tool)

    # --- Reference tools (Qt widgets; imported lazily to keep pure logic Qt-free) ---
    from eec.disciplines.electronics.tables.e_series_view import ESeriesTable
    disc.add(ReferenceTool(
        "e_series", "E-series values (E6–E96)", "tables",
        ESeriesTable,
        "Browse preferred resistor/capacitor values for any series and decade, "
        "filter, and click a value to copy it.",
    ))

    from eec.disciplines.electronics.tables.resistor_view import ResistorCodeTool
    disc.add(ReferenceTool(
        "resistor_codes", "Resistor color & SMD codes", "tables",
        ResistorCodeTool,
        "Decode 4/5/6-band color codes, encode a value to bands, and decode "
        "SMD markings (3/4-digit, R/K/M and EIA-96).",
    ))

    # --- Design guides ---
    guides_dir = Path(__file__).parent / "guides"
    disc.add(Guide(
        "guide_passives", "Passive components cheat sheet", "guides",
        str(guides_dir / "passives.md"),
        "Resistors, capacitors and inductors: units, body codes, series and "
        "combination formulas.",
    ))
    disc.add(Guide(
        "guide_opamps", "Op-amp topologies reference", "guides",
        str(guides_dir / "opamps.md"),
        "Common op-amp circuits with gain equations at a glance.",
    ))
    disc.add(Guide(
        "guide_filters", "Filter design notes", "guides",
        str(guides_dir / "filters.md"),
        "First/second-order filters: cutoff, Q, roll-off and Sallen-Key recipes.",
    ))
