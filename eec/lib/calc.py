"""Result/step model produced by declarative calculators (pure, no Qt)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CalcStep:
    """One step of a worked calculation shown to the user."""

    label: str = ""
    formula: str = ""
    result: str = ""


@dataclass
class CalcOut:
    """Everything a calculator returns: a headline result, steps and notes."""

    primary: str = ""
    steps: list = field(default_factory=list)  # list[CalcStep]
    notes: list = field(default_factory=list)  # list[str]
