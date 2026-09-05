"""Renders an SVG circuit schematic as a self-contained card."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QSizePolicy, QWidget


def svg_to_qimage(path, scale: float = 2.0) -> "QImage | None":
    """Render an SVG file to a QImage (for embedding in rich text)."""
    renderer = QSvgRenderer(str(path))
    if not renderer.isValid():
        return None
    default = renderer.defaultSize()
    size = default * scale
    image = QImage(size, QImage.Format_ARGB32_Premultiplied)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    return image


class SchematicView(QWidget):
    """Displays an SVG diagram, scaling to fit the available width while
    preserving the aspect ratio (an image card that works on any theme)."""

    def __init__(self, path: str = "", parent=None):
        super().__init__(parent)
        self._renderer = QSvgRenderer()
        self._valid = False
        if path:
            self.set_svg(path)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    def set_svg(self, path: str):
        self._renderer = QSvgRenderer(str(path))
        self._valid = self._renderer.isValid()
        self.updateGeometry()
        self.update()

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width: int) -> int:
        if not self._valid:
            return 0
        default = self._renderer.defaultSize()
        if default.width() <= 0:
            return 0
        return max(1, int(default.height() * width / default.width()))

    def paintEvent(self, _event):
        if not self._valid:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        size = self.size()
        default = self._renderer.defaultSize()
        if default.width() <= 0 or default.height() <= 0:
            painter.end()
            return
        scale = size.width() / default.width()
        height = default.height() * scale
        if height > size.height():
            scale = size.height() / default.height()
            width = default.width() * scale
        else:
            width = size.width()
        target = QRectF((size.width() - width) / 2, (size.height() - height) / 2,
                        width, height)
        self._renderer.render(painter, target)
        painter.end()
