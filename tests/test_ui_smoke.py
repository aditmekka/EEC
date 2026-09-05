"""Headless UI smoke tests: everything in the registry can be built as a widget."""
import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture(scope="module")
def registry():
    from eec.disciplines import build_registry
    return build_registry()


def test_registry_has_content(registry):
    items = list(registry.items())
    assert items
    disc_ids = {disc.id for _, disc in registry.disciplines()}
    for disc, tool in items:
        assert disc.id in disc_ids
        assert tool.category in {cat_id for cat_id, _ in disc.categories()}
    # ids must be unique within a discipline
    for _, disc in registry.disciplines():
        ids = [t.id for t in disc.tools]
        assert len(ids) == len(set(ids))


def test_calculators_build_forms(qapp, registry):
    from eec.ui.widgets.calc_form import CalcForm
    built = 0
    for _, tool in registry.items():
        if tool.kind == "calculator":
            form = CalcForm(tool)
            assert form.spec is tool
            built += 1
    assert built > 0


def test_reference_tools_build(qapp, registry):
    built = 0
    for _, tool in registry.items():
        if tool.kind == "tool" and tool.widget_factory is not None:
            widget = tool.widget_factory()
            assert widget is not None
            built += 1
    assert built > 0


def test_guides_exist(registry):
    guides = [t for _, t in registry.items() if t.kind == "guide"]
    assert guides
    for guide in guides:
        assert Path(guide.resource).is_file(), guide.resource


def test_app_window_builds(qapp, registry):
    from eec.ui.app_window import AppWindow
    window = AppWindow(registry, dark=False)
    assert window.stack.count() >= 3
    window.close()
