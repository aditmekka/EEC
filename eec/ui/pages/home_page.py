"""Home page: quick-launch cards generated from the registry."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from eec.core.registry import ToolRegistry

_KIND_LABEL = {"calculator": "CALCULATOR", "tool": "TOOL", "guide": "GUIDE"}


class HomePage(QWidget):
    open_requested = Signal(str, str)  # (discipline id, tool id)

    def __init__(self, registry: ToolRegistry, parent=None):
        super().__init__(parent)
        self.registry = registry

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(4)

        title = QLabel("Welcome")
        title.setObjectName("pageTitle")
        outer.addWidget(title)

        intro = QLabel(
            "Quick access to every engineering tool. Choose a discipline below, "
            "then open a calculator, reference table, or design guide."
        )
        intro.setObjectName("subtext")
        intro.setWordWrap(True)
        outer.addWidget(intro)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        column = QVBoxLayout(body)
        column.setContentsMargins(0, 12, 8, 8)
        column.setSpacing(8)

        for disc_id, disc in registry.disciplines():
            heading = QLabel(disc.title)
            heading.setObjectName("sectionTitle")
            column.addWidget(heading)

            subtitle = QLabel(
                f"{len(disc.tools)} tool" + ("s" if len(disc.tools) != 1 else "")
            )
            subtitle.setObjectName("subtext")
            column.addWidget(subtitle)

            grid = QGridLayout()
            grid.setSpacing(10)
            for index, tool in enumerate(disc.tools):
                row, col = divmod(index, 3)
                grid.addWidget(self._card(disc_id, tool), row, col)
            column.addLayout(grid)
            column.addSpacing(6)

        column.addStretch(1)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

    def _card(self, disc_id: str, tool) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        card.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        kind = QLabel(_KIND_LABEL.get(tool.kind, "TOOL"))
        kind.setObjectName("cardKind")
        layout.addWidget(kind)

        title = QLabel(tool.title)
        title.setObjectName("cardTitle")
        title.setWordWrap(True)
        layout.addWidget(title)

        desc = QLabel(tool.description or " ")
        desc.setObjectName("cardDesc")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        layout.addStretch(1)

        button = QPushButton("Open")
        button.setObjectName("ghostButton")
        button.clicked.connect(lambda _=False, tid=tool.id: self.open_requested.emit(disc_id, tid))
        layout.addWidget(button, 0, Qt.AlignRight)
        return card
