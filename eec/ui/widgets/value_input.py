"""A line edit that understands engineering/SI-prefix input (4.7k, 100n ...)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QWidget

from eec.lib import units


class ValueInput(QWidget):
    """Numeric input with an optional unit suffix.

    ``value()`` parses to a float and returns ``None`` when left blank.
    """

    changed = Signal()

    def __init__(self, unit: str = "", si: bool = True, parent=None):
        super().__init__(parent)
        self.unit = unit
        self.si = si
        self._invalid = False

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.edit = QLineEdit()
        self.edit.setPlaceholderText("e.g. 4.7k" if si else "e.g. 1500")
        layout.addWidget(self.edit, 1)
        if unit:
            label = QLabel(unit)
            label.setObjectName("unitLabel")
            layout.addWidget(label)
        self.edit.textChanged.connect(self._on_text_changed)

    # -- signals -----------------------------------------------------------
    def _on_text_changed(self, _text):
        self._set_error(False)
        self.changed.emit()

    # -- value handling ----------------------------------------------------
    def text(self) -> str:
        return self.edit.text().strip()

    def set_value(self, text: str):
        self.edit.setText(str(text))

    def value(self):
        """Parsed float, or ``None`` when blank. Raises ValueError if invalid."""
        text = self.text()
        if text == "":
            return None
        if self.si:
            return units.parse_eng(text)
        try:
            return float(text)
        except ValueError:
            raise ValueError(f"{text!r} is not a number") from None

    def is_valid(self, required: bool) -> bool:
        try:
            v = self.value()
        except ValueError:
            self._set_error(True)
            return False
        if required and v is None:
            self._set_error(True)
            return False
        self._set_error(False)
        return True

    # -- error highlight ---------------------------------------------------
    def _set_error(self, on: bool):
        if self._invalid == on:
            return
        self._invalid = on
        self.edit.setProperty("invalid", on)
        style = self.edit.style()
        style.unpolish(self.edit)
        style.polish(self.edit)
