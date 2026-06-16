from PySide6.QtWidgets import QWidget
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QVBoxLayout


class Sidebar(QWidget):

    def __init__(self):
        super().__init__()

        self.layout = QVBoxLayout()

        self.home_btn = QPushButton("Home")
        self.calc_btn = QPushButton("Calculators")
        self.tools_btn = QPushButton("Tools")
        self.settings_btn = QPushButton("Settings")

        self.layout.addWidget(self.home_btn)
        self.layout.addWidget(self.calc_btn)
        self.layout.addWidget(self.tools_btn)
        self.layout.addWidget(self.settings_btn)

        self.layout.addStretch()

        self.setLayout(self.layout)