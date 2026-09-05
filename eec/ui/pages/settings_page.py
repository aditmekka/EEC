"""Settings page: appearance preferences persisted via QSettings."""
from __future__ import annotations

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from eec import __version__


class SettingsPage(QWidget):
    theme_changed = Signal(bool)  # True => dark theme

    def __init__(self, parent=None):
        super().__init__(parent)
        self._settings = QSettings()
        self._busy = False

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(8)

        title = QLabel("Settings")
        title.setObjectName("pageTitle")
        outer.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        column = QVBoxLayout(body)
        column.setContentsMargins(0, 8, 8, 8)
        column.setSpacing(12)

        # --- Appearance ---
        section = QLabel("Appearance")
        section.setObjectName("sectionTitle")
        column.addWidget(section)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(6)

        theme_label = QLabel("Theme")
        theme_label.setObjectName("cardTitle")
        card_layout.addWidget(theme_label)

        self.light_rb = QRadioButton("Light")
        self.dark_rb = QRadioButton("Dark")
        row = QHBoxLayout()
        row.addWidget(self.light_rb)
        row.addWidget(self.dark_rb)
        row.addStretch(1)
        card_layout.addLayout(row)

        current_dark = bool(self._settings.value("theme/dark", False, type=bool))
        self.dark_rb.setChecked(current_dark)
        self.light_rb.setChecked(not current_dark)
        self.dark_rb.toggled.connect(self._on_theme_toggled)
        column.addWidget(card)

        # --- About ---
        section2 = QLabel("About")
        section2.setObjectName("sectionTitle")
        column.addWidget(section2)

        about = QFrame()
        about.setObjectName("card")
        about_layout = QVBoxLayout(about)
        about_layout.setContentsMargins(14, 12, 14, 12)
        text = QLabel(
            f"<b>EEC</b> v{__version__} — Engineering Companion.<br><br>"
            "A modular toolkit built on PySide6. Disciplines register their own "
            "calculators, reference tables, and guides; the interface is generated "
            "from that registry so new tools appear automatically.<br><br>"
            "Electronics is the first discipline. Mechanical, power, and control "
            "disciplines can be added later without touching the shell."
        )
        text.setWordWrap(True)
        text.setTextFormat(Qt.RichText)
        about_layout.addWidget(text)
        column.addWidget(about)

        column.addStretch(1)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

    def _on_theme_toggled(self, dark: bool):
        if self._busy:
            return
        self._busy = True
        self._settings.setValue("theme/dark", dark)
        self._busy = False
        self.theme_changed.emit(dark)
