"""Panel that renders a CalcOut: headline result + worked steps + notes."""
from __future__ import annotations

import html

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from eec.lib.calc import CalcOut


class ResultPanel(QFrame):
    """Shows a primary result, the formula steps, and any notes."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("resultPanel")
        self._primary_text = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 12)
        layout.setSpacing(6)

        head = QHBoxLayout()
        title = QLabel("RESULT")
        title.setObjectName("resultTitle")
        head.addWidget(title)
        head.addStretch(1)
        self.copy_btn = QPushButton("Copy")
        self.copy_btn.setObjectName("copyButton")
        self.copy_btn.setEnabled(False)
        self.copy_btn.clicked.connect(self._copy)
        head.addWidget(self.copy_btn)
        layout.addLayout(head)

        self.primary = QLabel("—")
        self.primary.setObjectName("primaryValue")
        self.primary.setWordWrap(True)
        self.primary.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.primary)

        self.steps = QLabel("")
        self.steps.setObjectName("stepsText")
        self.steps.setWordWrap(True)
        self.steps.setTextFormat(Qt.RichText)
        self.steps.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.steps)

        self.notes = QLabel("")
        self.notes.setObjectName("notesText")
        self.notes.setWordWrap(True)
        self.notes.setTextFormat(Qt.RichText)
        self.notes.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.notes)

    # -- public API --------------------------------------------------------
    def show_hint(self, message: str):
        self._primary_text = ""
        self.primary.setText("")
        self.steps.setText("")
        self.notes.setText(html.escape(message))
        self.copy_btn.setEnabled(False)

    def show_error(self, message: str):
        self._primary_text = ""
        self.primary.setText("")
        self.steps.setText("")
        self.notes.setText(
            f'<span style="color:#e5534b;font-weight:600;">⚠ {html.escape(message)}</span>'
        )
        self.copy_btn.setEnabled(False)

    def set_output(self, out: CalcOut):
        self._primary_text = out.primary or ""
        self.primary.setText(self._primary_text or "—")

        if out.steps:
            rows = []
            for step in out.steps:
                rows.append(
                    "<tr>"
                    f'<td style="white-space:nowrap;color:currentColor;opacity:0.75;">'
                    f"{html.escape(step.label)}</td>"
                    f'<td style="white-space:nowrap;font-family:Consolas,monospace;'
                    f'padding:0 14px;">{html.escape(step.formula)}</td>'
                    f'<td style="font-weight:600;white-space:nowrap;">'
                    f"{html.escape(step.result)}</td>"
                    "</tr>"
                )
            self.steps.setText(
                '<table cellpadding="3" cellspacing="0" style="font-size:13px;">'
                + "".join(rows)
                + "</table>"
            )
        else:
            self.steps.setText("")

        if out.notes:
            self.notes.setText("• " + "<br>• ".join(html.escape(n) for n in out.notes))
        else:
            self.notes.setText("")

        self.copy_btn.setEnabled(bool(self._primary_text))

    # -- helpers -----------------------------------------------------------
    def _copy(self):
        if self._primary_text:
            QGuiApplication.clipboard().setText(self._primary_text)
