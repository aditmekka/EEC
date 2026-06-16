from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QStackedWidget
)

from ui.sidebar import Sidebar

from ui.pages.home_page import HomePage
from ui.pages.calculators_page import CalculatorsPage
from ui.pages.tools_page import ToolsPage
from ui.pages.settings_page import SettingsPage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("EEC")
        self.resize(1200, 700)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout()

        self.sidebar = Sidebar()

        self.stack = QStackedWidget()

        self.home_page = HomePage()
        self.calc_page = CalculatorsPage()
        self.tools_page = ToolsPage()
        self.settings_page = SettingsPage()

        self.stack.addWidget(self.home_page)
        self.stack.addWidget(self.calc_page)
        self.stack.addWidget(self.tools_page)
        self.stack.addWidget(self.settings_page)

        self.sidebar.home_btn.clicked.connect(
            lambda: self.stack.setCurrentIndex(0)
        )

        self.sidebar.calc_btn.clicked.connect(
            lambda: self.stack.setCurrentIndex(1)
        )

        self.sidebar.tools_btn.clicked.connect(
            lambda: self.stack.setCurrentIndex(2)
        )

        self.sidebar.settings_btn.clicked.connect(
            lambda: self.stack.setCurrentIndex(3)
        )

        layout.addWidget(self.sidebar)
        layout.addWidget(self.stack)

        central.setLayout(layout)