"""Qt widget that browses the E-series preferred values."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from eec.disciplines.electronics.tables import e_series as es


class ESeriesTable(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        controls = QHBoxLayout()
        controls.setSpacing(6)
        controls.addWidget(QLabel("Series:"))

        self.series = QComboBox()
        for name in es.SERIES_NAMES:
            tol = es.TOLERANCE[name]
            self.series.addItem(f"{name}   (±{tol}%)", name)
        self.series.currentIndexChanged.connect(self.refresh)
        controls.addWidget(self.series)

        controls.addWidget(QLabel("Decade:"))
        self.decade = QComboBox()
        for label, exp in es.DECADES:
            self.decade.addItem(label, exp)
        self.decade.currentIndexChanged.connect(self.refresh)
        controls.addWidget(self.decade)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter… e.g. 4.7 or 470")
        self.search.textChanged.connect(self.refresh)
        controls.addWidget(self.search, 1)

        copy_all = QPushButton("Copy series")
        copy_all.clicked.connect(self.copy_series)
        controls.addWidget(copy_all)
        layout.addLayout(controls)

        hint = QLabel("Tip: click any value to copy it to the clipboard.")
        hint.setObjectName("hintLabel")
        layout.addWidget(hint)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["#", "Value"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.cellClicked.connect(self._cell_clicked)
        layout.addWidget(self.table, 1)

        self.refresh()

    # -- data --------------------------------------------------------------
    def _rows(self):
        series = self.series.currentData()
        exp = self.decade.currentData()
        values = es.values_for_decade(series, exp)
        query = self.search.text().strip().lower()
        rows = []
        for value in values:
            label = es.label(value)
            if query and query not in label.lower():
                continue
            rows.append((label, value))
        return rows

    def refresh(self):
        rows = self._rows()
        self.table.setRowCount(len(rows))
        for r, (label, value) in enumerate(rows):
            index_item = QTableWidgetItem(str(r + 1))
            index_item.setTextAlignment(Qt.AlignCenter)
            value_item = QTableWidgetItem(label)
            value_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(r, 0, index_item)
            self.table.setItem(r, 1, value_item)
        if not rows:
            self.table.setRowCount(1)
            self.table.setItem(0, 0, QTableWidgetItem(""))
            self.table.setItem(0, 1, QTableWidgetItem("No match"))

    def _cell_clicked(self, row, column):
        item = self.table.item(row, 1)
        if item and item.text():
            QApplication.clipboard().setText(item.text())

    def copy_series(self):
        labels = [r[0] for r in self._rows()]
        if labels:
            QApplication.clipboard().setText(", ".join(labels))
