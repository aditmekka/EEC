from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout


class CalculatorsPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        layout.addWidget(QLabel("Calculators"))

        self.setLayout(layout)