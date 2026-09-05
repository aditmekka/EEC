"""Dev helper: render key screens to PNG files for visual review.

Usage:  .venv\\Scripts\\python scripts/preview.py [out_dir]
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QFont, QFontDatabase  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eec.disciplines import build_registry  # noqa: E402
from eec.ui.app_window import AppWindow  # noqa: E402
from eec.ui.theme import apply_theme  # noqa: E402


def _load_system_fonts():
    candidates = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\seguisb.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            QFontDatabase.addApplicationFont(path)
    QFontDatabase.addApplicationFont(r"C:\Windows\Fonts\segoeui.ttf")


def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "preview"
    out_dir.mkdir(parents=True, exist_ok=True)

    app = QApplication([])
    _load_system_fonts()
    app.setFont(QFont("Segoe UI", 10))
    apply_theme(app, False)
    registry = build_registry()
    window = AppWindow(registry, dark=False)
    window.resize(1240, 800)
    window.show()
    app.processEvents()

    shots = {}

    # Home
    window.stack.setCurrentWidget(window.home)
    app.processEvents()
    shots["home"] = window.home

    # A calculator tool inside the electronics browser
    electronics = window._browsers["electronics"]
    window._open_discipline("electronics")
    electronics.open_tool("ohm_law")
    app.processEvents()
    shots["calculator_ohm"] = electronics.stack.currentWidget()

    # E-series table
    electronics.open_tool("e_series")
    app.processEvents()
    shots["e_series"] = electronics.stack.currentWidget()

    # Resistor codes (color tab)
    electronics.open_tool("resistor_codes")
    app.processEvents()
    shots["resistor_codes"] = electronics.stack.currentWidget()

    # Op-amp calculator
    electronics.open_tool("opamp_noninverting")
    app.processEvents()
    shots["calculator_opamp"] = electronics.stack.currentWidget()

    # A design guide (markdown view) — check text contrast
    electronics.open_tool("guide_filters")
    app.processEvents()
    shots["guide_filters"] = electronics.stack.currentWidget()

    # Overview page of the electronics discipline
    electronics._show_overview()
    window.stack.setCurrentWidget(electronics)
    app.processEvents()
    shots["discipline_overview"] = electronics

    # Settings
    window.stack.setCurrentWidget(window.settings)
    app.processEvents()
    shots["settings"] = window.settings

    for name, widget in shots.items():
        path = out_dir / f"{name}.png"
        widget.grab().save(str(path))
        print("saved", path)


if __name__ == "__main__":
    main()
