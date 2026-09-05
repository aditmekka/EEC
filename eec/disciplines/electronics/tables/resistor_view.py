"""Qt widgets: resistor color-band encoder/decoder and SMD code decoder."""
from __future__ import annotations

import re

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from eec.disciplines.electronics.tables import resistor_codes as rc
from eec.lib import units
from eec.lib.calc import CalcOut, CalcStep
from eec.ui.widgets.result_panel import ResultPanel
from eec.ui.widgets.value_input import ValueInput

fmt = units.format_eng

_BAND_COLORS = ["black", "brown", "red", "orange", "yellow",
                "green", "blue", "violet", "grey", "white", "gold", "silver"]
_DARK_TEXT = {"yellow", "white", "grey", "silver", "gold"}


def _chip(color: str) -> QLabel:
    label = QLabel(color.title() if color != "none" else "none")
    label.setAlignment(Qt.AlignCenter)
    label.setFixedSize(64, 26)
    if color == "none":
        label.setStyleSheet(
            "border:1px dashed #888; border-radius:4px; color:#888;")
    else:
        fg = "#1a1a1a" if color in _DARK_TEXT else "#ffffff"
        label.setStyleSheet(
            f"background:{rc.COLOR_HEX.get(color, '#ccc')}; color:{fg}; "
            "border-radius:4px; font-weight:600;")
    return label


def _chips_row(colors):
    row = QHBoxLayout()
    row.setSpacing(6)
    for color in colors:
        row.addWidget(_chip(color))
    row.addStretch(1)
    return row


# --------------------------------------------------------------------------
# Color-band tab
# --------------------------------------------------------------------------
class ColorBandsTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(10)

        # Mode switch
        mode_row = QHBoxLayout()
        self.decode_rb = QRadioButton("Decode bands → value")
        self.encode_rb = QRadioButton("Value → bands")
        self.decode_rb.setChecked(True)
        mode_row.addWidget(self.decode_rb)
        mode_row.addWidget(self.encode_rb)
        mode_row.addStretch(1)
        layout.addLayout(mode_row)

        self.decode_page = self._build_decode_page()
        self.encode_page = self._build_encode_page()
        layout.addWidget(self.decode_page)
        layout.addWidget(self.encode_page)
        layout.addStretch(1)

        self.decode_rb.toggled.connect(self._sync)
        self._sync()

    # -- decode page -------------------------------------------------------
    def _build_decode_page(self):
        page = QWidget()
        form = QFormLayout(page)
        form.setContentsMargins(0, 6, 0, 0)
        form.setVerticalSpacing(8)
        form.setHorizontalSpacing(14)

        self.band_count = QComboBox()
        for n in (4, 5, 6):
            self.band_count.addItem(f"{n} bands", n)
        self.band_count.currentIndexChanged.connect(self._sync_band_count)
        form.addRow("Band count", self.band_count)

        self.band_combos = []
        band_row = QHBoxLayout()
        band_row.setSpacing(4)
        defaults = ["brown", "black", "red", "gold", "brown", "brown"]
        for i in range(6):
            combo = QComboBox()
            for color in _BAND_COLORS:
                combo.addItem(color.title(), color)
            combo.setCurrentIndex(combo.findData(defaults[i]))
            self.band_combos.append(combo)
            wrap = QWidget()
            v = QVBoxLayout(wrap)
            v.setContentsMargins(0, 0, 0, 0)
            v.setSpacing(2)
            cap = QLabel(f"Band {i + 1}")
            cap.setObjectName("hintLabel")
            cap.setAlignment(Qt.AlignCenter)
            v.addWidget(cap)
            v.addWidget(combo)
            band_row.addWidget(wrap)
        form.addRow("Bands", band_row)

        btn = QPushButton("Decode")
        btn.setObjectName("primaryButton")
        btn.clicked.connect(self._do_decode)
        form.addRow("", btn)

        self.decode_result = ResultPanel()
        form.addRow("", self.decode_result)
        self._sync_band_count()
        return page

    def _sync_band_count(self):
        count = self.band_count.currentData() or 4
        for i, combo in enumerate(self.band_combos):
            combo.setVisible(i < count)
            combo.parentWidget().setVisible(i < count)

    def _do_decode(self):
        count = self.band_count.currentData() or 4
        bands = [combo.currentData() for combo in self.band_combos[:count]]
        if "none" in bands:
            self.decode_result.show_error("Choose a color for every active band.")
            return
        try:
            ohms, tolerance, tempco = rc.decode_color_bands(bands)
        except ValueError as exc:
            self.decode_result.show_error(str(exc))
            return
        steps = []
        for i, color in enumerate(bands):
            role = {0: "Digit 1", 1: "Digit 2", 2: "Digit 3"}.get(i, "")
            if i == len(bands) - 2:
                role = "Multiplier"
            elif i == len(bands) - 1:
                role = "Tolerance" if count <= 5 else "Tolerance"
            if count == 6 and i == 5:
                role = "Temp. coef."
            steps.append(CalcStep(label=role or f"Band {i + 1}", formula="",
                                  result=color.title()))
        steps.append(CalcStep(label="Value", formula="", result=fmt(ohms, "Ω")))
        notes = [f"Tolerance: ±{tolerance:g}%"]
        if tempco is not None:
            notes.append(f"Temperature coefficient: {tempco} ppm/K")
        self.decode_result.set_output(CalcOut(primary=fmt(ohms, "Ω"),
                                              steps=steps, notes=notes))

    # -- encode page -------------------------------------------------------
    def _build_encode_page(self):
        page = QWidget()
        form = QFormLayout(page)
        form.setContentsMargins(0, 6, 0, 0)
        form.setVerticalSpacing(8)
        form.setHorizontalSpacing(14)

        self.encode_value = ValueInput(unit="Ω")
        self.encode_value.set_value("470")
        form.addRow("Resistance", self.encode_value)

        self.tolerance = QComboBox()
        for label, value in (("±1%", 1), ("±2%", 2), ("±5%", 5),
                             ("±10%", 10), ("±20%", 20), ("±0.5%", 0.5)):
            self.tolerance.addItem(label, value)
        self.tolerance.setCurrentIndex(2)  # 5%
        form.addRow("Tolerance", self.tolerance)

        btn = QPushButton("Show bands")
        btn.setObjectName("primaryButton")
        btn.clicked.connect(self._do_encode)
        form.addRow("", btn)

        self.encode_err = QLabel("")
        self.encode_err.setWordWrap(True)
        form.addRow("", self.encode_err)

        self.encode_out = QWidget()
        out_layout = QVBoxLayout(self.encode_out)
        out_layout.setContentsMargins(0, 4, 0, 0)
        out_layout.setSpacing(4)
        self._encode_rows = []
        for bands in (4, 5):
            label = QLabel(f"{bands}-band:")
            label.setObjectName("hintLabel")
            out_layout.addWidget(label)
            row_host = QWidget()
            self._encode_rows.append((row_host, bands))
            out_layout.addWidget(row_host)
        form.addRow("", self.encode_out)
        return page

    def _do_encode(self):
        try:
            value = self.encode_value.value()
        except ValueError:
            value = None
        if value is None:
            self.encode_err.setText("Enter a valid resistance value.")
            self.encode_err.setStyleSheet("color:#e5534b;")
            return
        tol = self.tolerance.currentData()
        try:
            for host, bands in self._encode_rows:
                colors = rc.encode_color_bands(value, tol, band_count=bands)
                self._fill_row(host, colors)
            self.encode_err.setText("")
        except ValueError as exc:
            self.encode_err.setText(str(exc))
            self.encode_err.setStyleSheet("color:#e5534b;")

    def _fill_row(self, host, colors):
        # Clear previous chips
        old = host.layout()
        if old is not None:
            while old.count():
                item = old.takeAt(0)
                w = item.widget()
                if w is not None:
                    w.deleteLater()
            old.deleteLater()
        host.setLayout(_chips_row(colors))

    # -- mode sync ---------------------------------------------------------
    def _sync(self):
        decode = self.decode_rb.isChecked()
        self.decode_page.setVisible(decode)
        self.encode_page.setVisible(not decode)
        if not decode:
            self._do_encode()


# --------------------------------------------------------------------------
# SMD tab
# --------------------------------------------------------------------------
class SMDTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(10)

        intro = QLabel(
            "Enter an SMD marking: 3-digit (473), 4-digit (4701), R/K/M decimal "
            "(4R7, 2K2), or EIA-96 (01C)."
        )
        intro.setObjectName("toolDesc")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        row = QHBoxLayout()
        self.marking = QLineEdit()
        self.marking.setPlaceholderText("e.g. 473  ·  4R7  ·  01C")
        row.addWidget(self.marking, 1)
        button = QPushButton("Decode")
        button.setObjectName("primaryButton")
        button.clicked.connect(self._decode)
        row.addWidget(button)
        layout.addLayout(row)

        self.result = ResultPanel()
        layout.addWidget(self.result)
        layout.addStretch(1)

    def _decode(self):
        mark = self.marking.text().strip()
        if not mark:
            self.result.show_error("Enter a marking to decode.")
            return
        try:
            ohms = rc.decode_smd(mark)
        except ValueError as exc:
            self.result.show_error(str(exc))
            return
        style = self._style_of(mark)
        steps = [CalcStep(label="Format", formula="", result=style),
                 CalcStep(label="Value", formula="", result=fmt(ohms, "Ω"))]
        self.result.set_output(CalcOut(primary=fmt(ohms, "Ω"), steps=steps))

    @staticmethod
    def _style_of(mark):
        if re.fullmatch(r"\d{3}", mark):
            return "3-digit (5%)"
        if re.fullmatch(r"\d{4}", mark):
            return "4-digit (1%)"
        if re.fullmatch(r"\d*[RKM]\d*", mark, re.IGNORECASE):
            return "R/K/M decimal"
        return "EIA-96 (1%)"


class ResistorCodeTool(QWidget):
    """Combined resistor color-code and SMD-code tool."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)

        title = QLabel("Resistor codes")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(ColorBandsTab(), "Color bands")
        tabs.addTab(SMDTab(), "SMD codes")
        layout.addWidget(tabs, 1)
