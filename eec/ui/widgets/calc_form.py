"""Auto-generated form widget for a declarative :class:`Calculator`."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from eec.core.registry import Calculator, FieldSpec
from .result_panel import ResultPanel
from .schematic_view import SchematicView
from .value_input import ValueInput


class CalcForm(QWidget):
    """Builds inputs from ``spec.fields`` and runs ``spec.compute``."""

    def __init__(self, spec: Calculator, parent=None):
        super().__init__(parent)
        self.spec = spec
        self.inputs = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        column = QVBoxLayout(body)
        column.setContentsMargins(20, 16, 20, 16)
        column.setSpacing(10)

        if spec.description:
            desc = QLabel(spec.description)
            desc.setObjectName("toolDesc")
            desc.setWordWrap(True)
            column.addWidget(desc)

        if spec.diagram:
            ref_label = QLabel("Circuit reference")
            ref_label.setObjectName("subtext")
            column.addWidget(ref_label)
            column.addWidget(SchematicView(spec.diagram))

        form_host = QWidget()
        form = QFormLayout(form_host)
        form.setContentsMargins(0, 0, 0, 0)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(10)
        for field in spec.fields:
            widget = self._build_field(form, field)
            if widget is not None:
                form.addRow(self._label(field), widget)
        column.addWidget(form_host)

        button_row = QHBoxLayout()
        self.calc_btn = QPushButton("Calculate")
        self.calc_btn.setObjectName("primaryButton")
        self.calc_btn.clicked.connect(self.run)
        button_row.addWidget(self.calc_btn)
        button_row.addStretch(1)
        column.addLayout(button_row)

        self.result = ResultPanel()
        self.result.show_hint("Enter the values above and press Calculate.")
        column.addWidget(self.result)
        column.addStretch(1)

        scroll.setWidget(body)
        root.addWidget(scroll)
        self.calc_btn.setFocus()

    def _label(self, field: FieldSpec) -> QLabel:
        text = field.label + (" *" if field.required else "")
        label = QLabel(text)
        label.setObjectName("fieldLabel")
        return label

    def _build_field(self, form: QFormLayout, field: FieldSpec):
        if field.kind == "choice":
            combo = QComboBox()
            for label, value in field.choices:
                combo.addItem(label, value)
            if field.default:
                index = combo.findData(field.default)
                if index >= 0:
                    combo.setCurrentIndex(index)
            self.inputs[field.key] = combo
            return combo

        widget = ValueInput(unit=field.unit, si=field.si)
        if field.default:
            widget.set_value(field.default)
        self.inputs[field.key] = widget
        return widget

    def run(self):
        values = {}
        for field in self.spec.fields:
            widget = self.inputs[field.key]
            if isinstance(widget, ValueInput):
                if not widget.is_valid(field.required):
                    self.result.show_error(f"Enter a valid value for “{field.label}”.")
                    return
                values[field.key] = widget.value()
            else:
                values[field.key] = widget.currentData()
        try:
            out = self.spec.compute(values)
        except ValueError as exc:
            self.result.show_error(str(exc))
            return
        self.result.set_output(out)
