from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout


class HomePage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("Electronics Engineer Companion")
        layout.addWidget(title)

        self.setLayout(layout)