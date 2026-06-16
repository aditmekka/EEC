from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout


class ToolsPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        layout.addWidget(QLabel("Tools"))

        self.setLayout(layout)