"""Core data model: disciplines, tools, and the registry that holds them."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple


@dataclass
class FieldSpec:
    """Declaration of one input of a declarative calculator."""

    key: str
    label: str
    unit: str = ""
    si: bool = True                  # accept SI prefixes (k, M, u, n ...)
    default: str = ""
    required: bool = False
    kind: str = "number"             # "number" | "choice"
    choices: List[Tuple[str, str]] = field(default_factory=list)  # [(label, value)]


class Tool:
    """Common metadata for anything a discipline can host."""

    kind = "tool"

    def __init__(self, id_: str, title: str, category: str, description: str = ""):
        self.id = id_
        self.title = title
        self.category = category
        self.description = description


class Calculator(Tool):
    """Declarative calculator: fields + a pure ``compute(values) -> CalcOut``.

    The UI is generated automatically from the field declarations.
    ``compute`` receives a dict mapping each field key to a float (for number
    fields, or ``None`` when left blank) or a str (for choice fields).
    """

    kind = "calculator"

    def __init__(self, id_, title, category, description="", fields=None, compute=None,
                 diagram: str = ""):
        super().__init__(id_, title, category, description)
        self.fields: List[FieldSpec] = list(fields or [])
        self.compute = compute
        self.diagram = diagram  # optional path to an SVG schematic


class ReferenceTool(Tool):
    """A tool rendered by a custom widget factory (tables, decoders ...)."""

    kind = "tool"

    def __init__(self, id_, title, category, widget_factory: Optional[Callable] = None,
                 description: str = ""):
        super().__init__(id_, title, category, description)
        self.widget_factory = widget_factory  # callable() -> QWidget


class Guide(Tool):
    """A static markdown reference document."""

    kind = "guide"

    def __init__(self, id_, title, category, resource: str = "", description: str = ""):
        super().__init__(id_, title, category, description)
        self.resource = resource  # path to a markdown file


class Discipline:
    """A self-contained domain (electronics, mechanical, ...) with categories + tools."""

    def __init__(self, id_: str, title: str):
        self.id = id_
        self.title = title
        self.tools: List[Tool] = []
        self._categories: List[Tuple[str, str]] = []  # ordered (id, title)
        self._titles = {}

    def category(self, cat_id: str, title: str = "") -> str:
        """Declare (or rename) a category, preserving declaration order."""
        if cat_id not in self._titles:
            self._categories.append((cat_id, title or cat_id))
            self._titles[cat_id] = title or cat_id
        elif title:
            self._titles[cat_id] = title
            self._categories = [(c, title if c == cat_id else t) for c, t in self._categories]
        return cat_id

    def add(self, tool: Tool) -> Tool:
        self.tools.append(tool)
        return tool

    def category_title(self, cat_id: str) -> str:
        return self._titles.get(cat_id, cat_id)

    def categories(self) -> List[Tuple[str, str]]:
        return list(self._categories)

    def items_in(self, cat_id: str) -> List[Tool]:
        return [t for t in self.tools if t.category == cat_id]


class ToolRegistry:
    """Collects every registered discipline in declaration order."""

    def __init__(self):
        self._disciplines: dict = {}
        self._order: List[str] = []

    def discipline(self, id_: str, title: str = "") -> Discipline:
        if id_ not in self._disciplines:
            disc = Discipline(id_, title or id_)
            self._disciplines[id_] = disc
            self._order.append(id_)
        return self._disciplines[id_]

    def disciplines(self) -> List[Tuple[str, Discipline]]:
        return [(i, self._disciplines[i]) for i in self._order]

    def items(self):
        """Yield (discipline, tool) for every registered tool."""
        for _, disc in self.disciplines():
            for tool in disc.tools:
                yield disc, tool

    def find(self, disc_id: str, tool_id: str) -> Optional[Tool]:
        disc = self._disciplines.get(disc_id)
        if not disc:
            return None
        for tool in disc.tools:
            if tool.id == tool_id:
                return tool
        return None
