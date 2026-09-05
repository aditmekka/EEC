import sys

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from eec.disciplines import build_registry
from eec.ui.app_window import AppWindow
from eec.ui.theme import apply_theme


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("EEC")
    app.setOrganizationName("EEC")

    settings = QSettings()
    dark = bool(settings.value("theme/dark", False, type=bool))
    apply_theme(app, dark)

    registry = build_registry()
    window = AppWindow(registry, dark=dark)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()