"""Sidebar with Home, one entry per registered discipline, and Settings."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from eec import __version__
from eec.core.registry import ToolRegistry


class Sidebar(QWidget):
    def __init__(self, registry: ToolRegistry, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(215)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 18, 12, 12)
        layout.setSpacing(4)

        title = QLabel("EEC")
        title.setObjectName("sidebarTitle")
        layout.addWidget(title)

        subtitle = QLabel("Engineering Companion")
        subtitle.setObjectName("sidebarSubtitle")
        layout.addWidget(subtitle)
        layout.addSpacing(14)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        self.home_btn = self._nav_button("⌂  Home")
        layout.addWidget(self.home_btn)

        label = QLabel("DISCIPLINES")
        label.setObjectName("sidebarSection")
        layout.addWidget(label)

        self.disc_buttons = {}
        for disc_id, disc in registry.disciplines():
            button = self._nav_button(disc.title)
            self.disc_buttons[disc_id] = button
            layout.addWidget(button)

        layout.addStretch(1)

        self.settings_btn = self._nav_button("⚙  Settings")
        layout.addWidget(self.settings_btn)

        version = QLabel(f"v{__version__}")
        version.setObjectName("versionLabel")
        version.setAlignment(Qt.AlignCenter)
        layout.addWidget(version)

        for button in [self.home_btn, self.settings_btn, *self.disc_buttons.values()]:
            self._group.addButton(button)
        self.home_btn.setChecked(True)

    def _nav_button(self, text: str) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("navButton")
        button.setCheckable(True)
        button.setCursor(Qt.PointingHandCursor)
        return button
