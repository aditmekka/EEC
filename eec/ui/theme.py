"""Light / dark theme handling (palette + stylesheet)."""
from __future__ import annotations

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication


def apply_theme(app: QApplication, dark: bool) -> None:
    app.setStyle("Fusion")
    if dark:
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#1e222a"))
        palette.setColor(QPalette.WindowText, QColor("#e6e9ef"))
        palette.setColor(QPalette.Base, QColor("#262b35"))
        palette.setColor(QPalette.AlternateBase, QColor("#2b313d"))
        palette.setColor(QPalette.ToolTipBase, QColor("#2b313d"))
        palette.setColor(QPalette.ToolTipText, QColor("#e6e9ef"))
        palette.setColor(QPalette.Text, QColor("#e6e9ef"))
        palette.setColor(QPalette.Button, QColor("#2b313d"))
        palette.setColor(QPalette.ButtonText, QColor("#e6e9ef"))
        palette.setColor(QPalette.BrightText, QColor("#ff8080"))
        palette.setColor(QPalette.Highlight, QColor("#4f8cff"))
        palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
        palette.setColor(QPalette.Link, QColor("#6ea8ff"))
    else:
        # Build the light palette explicitly rather than using the system's
        # standard palette — on a Windows dark-mode machine that palette has
        # light text colors, which would render invisible on our light UI.
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#f4f5f7"))
        palette.setColor(QPalette.WindowText, QColor("#20242e"))
        palette.setColor(QPalette.Base, QColor("#ffffff"))
        palette.setColor(QPalette.AlternateBase, QColor("#eef0f4"))
        palette.setColor(QPalette.ToolTipBase, QColor("#ffffff"))
        palette.setColor(QPalette.ToolTipText, QColor("#20242e"))
        palette.setColor(QPalette.Text, QColor("#20242e"))
        palette.setColor(QPalette.Button, QColor("#eef0f4"))
        palette.setColor(QPalette.ButtonText, QColor("#20242e"))
        palette.setColor(QPalette.BrightText, QColor("#d64545"))
        palette.setColor(QPalette.Highlight, QColor("#2f6feb"))
        palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
        palette.setColor(QPalette.Link, QColor("#2f6feb"))
    app.setPalette(palette)
    app.setStyleSheet(_qss(dark))


_COLORS_LIGHT = {
    "BG": "#f4f5f7", "SURFACE": "#ffffff", "SURFACE2": "#eef0f4", "TEXT": "#20242e",
    "SUB": "#5d6675", "ACCENT": "#2f6feb", "BORDER": "#e0e4ea", "INPUT": "#ffffff",
    "HOVER": "#e8f0fe", "DANGER": "#d64545",
}
_COLORS_DARK = {
    "BG": "#1e222a", "SURFACE": "#262b35", "SURFACE2": "#2b313d", "TEXT": "#e6e9ef",
    "SUB": "#9aa3b2", "ACCENT": "#4f8cff", "BORDER": "#39414f", "INPUT": "#20252e",
    "HOVER": "#33415c", "DANGER": "#ff6b6b",
}

# Tokens ($BG, $SURFACE, ...) are replaced at runtime so CSS braces stay untouched.
_QSS = """
QMainWindow, QWidget#central { background: $BG; color: $TEXT; }
QStackedWidget { background: $BG; }
QLabel { background: transparent; color: $TEXT; }

QWidget#sidebar { background: $SURFACE2; border-right: 1px solid $BORDER; }
QLabel#sidebarTitle { font-size: 22px; font-weight: 700; }
QLabel#sidebarSubtitle { color: $SUB; font-size: 12px; }
QLabel#sidebarSection { color: $SUB; font-size: 10px; letter-spacing: 1px; margin-top: 8px; }
QLabel#versionLabel { color: $SUB; font-size: 11px; padding-top: 8px; }

QPushButton#navButton { text-align: left; padding: 8px 10px; border: none;
    border-radius: 6px; background: transparent; font-size: 13px; }
QPushButton#navButton:hover { background: $HOVER; }
QPushButton#navButton:checked { background: $ACCENT; color: #ffffff; }

QLabel#pageTitle { font-size: 24px; font-weight: 700; }
QLabel#sectionTitle { font-size: 16px; font-weight: 600; margin-top: 6px; }
QLabel#subtext { color: $SUB; }
QLabel#toolDesc { color: $SUB; }
QLabel#hintLabel { color: $SUB; font-size: 12px; }

QFrame#card { background: $SURFACE; border: 1px solid $BORDER; border-radius: 8px; }
QFrame#card:hover { border: 1px solid $ACCENT; }
QLabel#cardKind { color: $ACCENT; font-size: 10px; font-weight: 600; letter-spacing: 1px; }
QLabel#cardTitle { font-size: 14px; font-weight: 600; }
QLabel#cardDesc { color: $SUB; font-size: 12px; }
QLabel#fieldLabel { color: $TEXT; }
QLabel#unitLabel { color: $SUB; }

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: $INPUT; color: $TEXT; border: 1px solid $BORDER;
    border-radius: 6px; padding: 5px 8px; selection-background-color: $ACCENT; }
QLineEdit:focus, QComboBox:focus { border: 1px solid $ACCENT; }
QLineEdit[invalid="true"] { border: 1px solid $DANGER; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView { background: $SURFACE; color: $TEXT;
    selection-background-color: $ACCENT; selection-color: #ffffff; }

QPushButton { background: $SURFACE2; color: $TEXT; border: 1px solid $BORDER;
    border-radius: 6px; padding: 6px 14px; }
QPushButton:hover { background: $HOVER; }
QPushButton:pressed { background: $SURFACE2; }
QPushButton#primaryButton { background: $ACCENT; color: #ffffff; border: none;
    font-weight: 600; padding: 8px 20px; }
QPushButton#primaryButton:hover { background: $ACCENT; }
QPushButton#ghostButton { background: transparent; border: 1px solid $BORDER; }
QPushButton#copyButton { background: transparent; border: 1px solid $BORDER;
    padding: 3px 10px; font-size: 12px; }

QFrame#resultPanel { background: $SURFACE; border: 1px solid $BORDER;
    border-radius: 8px; }
QLabel#resultTitle { color: $SUB; font-size: 11px; font-weight: 600;
    letter-spacing: 1px; }
QLabel#primaryValue { font-size: 22px; font-weight: 700; }
QLabel#stepsText { color: $TEXT; font-size: 12px; }
QLabel#notesText { color: $SUB; font-size: 12px; }

QScrollArea { background: $BG; border: none; }
QScrollArea > QWidget > QWidget { background: $BG; }

QTreeWidget { background: $BG; color: $TEXT; border: none; outline: none; }
QTreeWidget::item { color: $TEXT; height: 26px; padding: 2px 6px; border-radius: 4px; }
QTreeWidget::item:selected { background: $ACCENT; color: #ffffff; }
QTreeWidget::item:hover:!selected { background: $HOVER; }
QTreeWidget::branch { background: transparent; }

QTableWidget { background: $SURFACE; border: 1px solid $BORDER; border-radius: 6px;
    gridline-color: $BORDER; selection-background-color: $ACCENT; selection-color: #fff; }
QHeaderView::section { background: $SURFACE2; color: $SUB; border: none;
    border-bottom: 1px solid $BORDER; padding: 6px; font-weight: 600; }
QTableWidget::item { color: $TEXT; padding: 2px 6px; }

QTextBrowser { background: $SURFACE; color: $TEXT; border: 1px solid $BORDER;
    border-radius: 8px; padding: 12px; }

QTabWidget::pane { border: 1px solid $BORDER; border-radius: 8px; background: $SURFACE; }
QTabBar::tab { background: transparent; color: $SUB; border: 1px solid $BORDER;
    border-top-left-radius: 6px; border-top-right-radius: 6px; padding: 6px 14px;
    margin-right: 3px; }
QTabBar::tab:selected { background: $ACCENT; color: #ffffff; border-color: $ACCENT; }
QTabBar::tab:hover:!selected { background: $HOVER; }
QRadioButton { spacing: 8px; }
QGroupBox { border: 1px solid $BORDER; border-radius: 8px; margin-top: 12px;
    padding-top: 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; color: $SUB; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: $BORDER; border-radius: 5px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QToolTip { background: $SURFACE2; color: $TEXT; border: 1px solid $BORDER; }
"""


def _qss(dark: bool) -> str:
    colors = _COLORS_DARK if dark else _COLORS_LIGHT
    css = _QSS
    # Replace longer tokens first so e.g. $SURFACE2 is not clobbered by $SURFACE.
    for token, value in sorted(colors.items(), key=lambda kv: -len(kv[0])):
        css = css.replace(f"${token}", value)
    return css
