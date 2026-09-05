"""Generic browser: one discipline's tools in a tree on the left, host on the right."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from eec.core.registry import Calculator, Discipline, Guide, ReferenceTool, Tool
from .calc_form import CalcForm
from .markdown_view import MarkdownView

_KIND_LABEL = {"calculator": "CALCULATOR", "tool": "TOOL", "guide": "GUIDE"}


class ToolBrowser(QWidget):
    """Left: category/tool tree. Right: an overview page + each tool's page."""

    def __init__(self, disc: Discipline, parent=None):
        super().__init__(parent)
        self.disc = disc
        self._pages = {}  # tool.id -> widget

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setFixedWidth(235)

        overview = QTreeWidgetItem(["Overview"])
        overview.setData(0, Qt.UserRole, ("overview", None))
        self.tree.addTopLevelItem(overview)

        for cat_id, cat_title in disc.categories():
            node = QTreeWidgetItem([cat_title])
            node.setData(0, Qt.UserRole, ("cat", cat_id))
            for tool in disc.items_in(cat_id):
                child = QTreeWidgetItem([tool.title])
                child.setData(0, Qt.UserRole, ("tool", tool.id))
                child.setToolTip(0, tool.description or tool.title)
                node.addChild(child)
            self.tree.addTopLevelItem(node)
            node.setExpanded(True)

        self.stack = QStackedWidget()
        self._overview_page = self._build_overview()
        self.stack.addWidget(self._overview_page)

        self.tree.itemSelectionChanged.connect(self._on_selection)
        layout.addWidget(self.tree)
        layout.addWidget(self.stack, 1)

        self.tree.setCurrentItem(overview)

    # -- tool page management ----------------------------------------------
    def _make_widget(self, tool: Tool) -> QWidget:
        if isinstance(tool, Calculator):
            return CalcForm(tool)
        if isinstance(tool, ReferenceTool) and tool.widget_factory:
            return tool.widget_factory()
        if isinstance(tool, Guide):
            return MarkdownView(tool.resource)
        return QWidget()

    def open_tool(self, tool_id: str):
        page = self._pages.get(tool_id)
        if page is None:
            tool = next((t for t in self.disc.tools if t.id == tool_id), None)
            if tool is None:
                return
            page = self._make_widget(tool)
            self._pages[tool_id] = page
            self.stack.addWidget(page)
        self.stack.setCurrentWidget(page)

    def _show_overview(self):
        self.stack.setCurrentWidget(self._overview_page)

    def _on_selection(self):
        item = self.tree.currentItem()
        if item is None:
            return
        role = item.data(0, Qt.UserRole)
        if role and role[0] == "tool":
            self.open_tool(role[1])
        else:
            self._show_overview()

    # -- overview ----------------------------------------------------------
    def _build_overview(self) -> QWidget:
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(24, 18, 24, 18)
        title = QLabel(self.disc.title)
        title.setObjectName("pageTitle")
        outer.addWidget(title)
        count = len(self.disc.tools)
        subtitle = QLabel(f"{count} tools in {len(self.disc.categories())} categories")
        subtitle.setObjectName("subtext")
        outer.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        column = QVBoxLayout(body)
        column.setContentsMargins(0, 8, 8, 8)
        column.setSpacing(8)

        for cat_id, cat_title in self.disc.categories():
            heading = QLabel(cat_title)
            heading.setObjectName("sectionTitle")
            column.addWidget(heading)
            for tool in self.disc.items_in(cat_id):
                column.addWidget(self._card(tool))
        column.addStretch(1)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)
        return page

    def _card(self, tool: Tool) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        card.setCursor(Qt.PointingHandCursor)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(3)

        kind = QLabel(_KIND_LABEL.get(tool.kind, "TOOL"))
        kind.setObjectName("cardKind")
        layout.addWidget(kind)

        title = QLabel(tool.title)
        title.setObjectName("cardTitle")
        layout.addWidget(title)

        desc = QLabel(tool.description or "")
        desc.setObjectName("cardDesc")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        button = QPushButton("Open")
        button.setObjectName("ghostButton")
        button.clicked.connect(lambda _=False, t=tool: self.open_tool(t.id))
        layout.addWidget(button, 0, Qt.AlignRight)
        return card
