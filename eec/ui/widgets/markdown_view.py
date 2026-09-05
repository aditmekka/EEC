"""A tiny markdown renderer + view, used for reference/design guides."""
from __future__ import annotations

import html
import re
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QPalette, QTextDocument
from PySide6.QtWidgets import QTextBrowser, QVBoxLayout, QWidget

from .schematic_view import svg_to_qimage


def _inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<i>\1</i>", text)
    return text


def render_markdown(text: str) -> str:
    """Convert a small markdown subset (headings, lists, bold/code) to HTML."""
    out: list = []
    list_kind = None  # 'ul' | 'ol'
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        if not stripped:
            if list_kind:
                out.append(f"</{list_kind}>")
                list_kind = None
            i += 1
            continue

        header = re.match(r"^(#{1,6})\s+(.*)$", raw)
        if header:
            if list_kind:
                out.append(f"</{list_kind}>")
                list_kind = None
            level = len(header.group(1))
            out.append(f"<h{level}>{_inline(header.group(2))}</h{level}>")
            i += 1
            continue

        image = re.match(r"^\s*!\[([^\]]*)\]\(([^)]+)\)\s*$", raw)
        if image:
            out.append(
                f'<p><img src="{image.group(2)}" alt="{html.escape(image.group(1))}" '
                f'style="max-width:100%;"></p>'
            )
            i += 1
            continue

        rule = re.match(r"^\s*(---+|\*\*\*+)\s*$", raw)
        if rule:
            if list_kind:
                out.append(f"</{list_kind}>")
                list_kind = None
            out.append("<hr>")
            i += 1
            continue

        bullet = re.match(r"^\s*[-*+]\s+(.*)$", raw)
        numbered = re.match(r"^\s*\d+[.)]\s+(.*)$", raw)
        if bullet or numbered:
            tag = "ul" if bullet else "ol"
            if list_kind != tag:
                if list_kind:
                    out.append(f"</{list_kind}>")
                out.append(f"<{tag}>")
                list_kind = tag
            out.append(f"<li>{_inline((bullet or numbered).group(1))}</li>")
            i += 1
            continue

        if list_kind:
            out.append(f"</{list_kind}>")
            list_kind = None
        out.append(f"<p>{_inline(stripped)}</p>")
        i += 1

    if list_kind:
        out.append(f"</{list_kind}>")
    return "\n".join(out)


class MarkdownView(QWidget):
    """Read-only rendered view of a markdown guide."""

    def __init__(self, path: str = "", parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.view = QTextBrowser()
        self.view.setOpenExternalLinks(True)
        layout.addWidget(self.view)
        if path:
            self.load(path)

    def load(self, path: str):
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError:
            text = f"*Could not load guide:* `{path}`"

        body = render_markdown(text)
        # Resolve embedded images (relative to the guide file) and register
        # them as document resources so QTextBrowser can render them.
        base_dir = Path(path).resolve().parent
        resources = {}
        counter = [0]

        def _replace(match):
            key = f"eecimg{counter[0]}"
            counter[0] += 1
            target = (base_dir / match.group(1)).resolve()
            qimg = svg_to_qimage(target)
            if qimg is not None:
                resources[key] = qimg
                return f'src="{key}"'
            return match.group(0)

        body = re.sub(r'src="([^"]+\.svg)"', _replace, body)

        text_color = self.view.palette().color(QPalette.Text).name()
        bg_color = self.view.palette().color(QPalette.Base).name()
        html = (
            "<style>"
            f"body{{font-family:Segoe UI,sans-serif;color:{text_color};"
            f"background:{bg_color};}} "
            "h1,h2,h3{color:inherit;} code{font-family:Consolas,monospace;"
            "background:rgba(127,127,127,.15);padding:1px 5px;border-radius:4px;} "
            "table{border-collapse:collapse;} td,th{border:1px solid rgba(127,127,127,.3);"
            "padding:3px 8px;} li{margin:2px 0;} img{display:block;margin:8px 0;}"
            "</style>" + body
        )
        document = QTextDocument(self.view)
        for key, qimg in resources.items():
            document.addResource(QTextDocument.ImageResource, QUrl(key), qimg)
        document.setHtml(html)
        self.view.setDocument(document)
