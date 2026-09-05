"""Main application window: wires the sidebar, pages and theme together."""
from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QStackedWidget,
    QWidget,
)

from eec.core.registry import ToolRegistry
from .nav import Sidebar
from .pages.home_page import HomePage
from .pages.settings_page import SettingsPage
from .theme import apply_theme
from .widgets.tool_browser import ToolBrowser


class AppWindow(QMainWindow):
    def __init__(self, registry: ToolRegistry, dark: bool = False, parent=None):
        super().__init__(parent)
        self.registry = registry
        self._dark = dark

        self.setWindowTitle("EEC — Engineering Companion")
        self.resize(1240, 800)

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = Sidebar(registry)
        layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)

        self._disc_index = {}
        self._browsers = {}

        self.home = HomePage(registry)
        self.home.open_requested.connect(self._open_from_home)
        self.stack.addWidget(self.home)

        for disc_id, disc in registry.disciplines():
            browser = ToolBrowser(disc)
            self._browsers[disc_id] = browser
            self._disc_index[disc_id] = self.stack.addWidget(browser)

        self.settings = SettingsPage()
        self.settings.theme_changed.connect(self._apply_theme)
        self._settings_index = self.stack.addWidget(self.settings)

        # Wire sidebar buttons
        self.sidebar.home_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.home))
        for disc_id in self._disc_index:
            button = self.sidebar.disc_buttons[disc_id]
            button.clicked.connect(lambda _=False, did=disc_id: self._open_discipline(did))
        self.sidebar.settings_btn.clicked.connect(
            lambda: self.stack.setCurrentWidget(self.settings)
        )

        self.stack.setCurrentWidget(self.home)

    # -- navigation helpers ------------------------------------------------
    def _open_discipline(self, disc_id: str):
        index = self._disc_index.get(disc_id)
        if index is not None:
            self.stack.setCurrentIndex(index)

    def _open_from_home(self, disc_id: str, tool_id: str):
        if disc_id in self._browsers:
            self._open_discipline(disc_id)
            self._browsers[disc_id].open_tool(tool_id)

    def _apply_theme(self, dark: bool):
        self._dark = dark
        app = QApplication.instance()
        if app is not None:
            apply_theme(app, dark)
        settings = QSettings()
        settings.setValue("theme/dark", dark)
