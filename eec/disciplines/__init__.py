"""Discovery: builds the registry from every registered discipline package.

To add a new engineering domain (e.g. ``mechanical``) later::

    EEC/
      eec/
        disciplines/
          __init__.py            # add "eec.disciplines.mechanical" below
          mechanical/
            __init__.py          # def register(reg): ...
            ...
"""
from __future__ import annotations

import importlib

# Modules exposing a ``register(reg: ToolRegistry)`` function.
DISCIPLINE_MODULES = [
    "eec.disciplines.electronics",
]


def build_registry():
    from eec.core.registry import ToolRegistry

    registry = ToolRegistry()
    for module_name in DISCIPLINE_MODULES:
        module = importlib.import_module(module_name)
        register = getattr(module, "register", None)
        if callable(register):
            register(registry)
    return registry
