"""Helpers for engineering-notation numbers and SI prefixes (no Qt)."""
from __future__ import annotations

import math
import re

# Exponent -> prefix label for the range we format.
_PREFIX_EXP = {-12: "p", -9: "n", -6: "u", -3: "m", 0: "", 3: "k", 6: "M", 9: "G", 12: "T"}
_PREFIX_FACTOR = {label: 10.0 ** exp for exp, label in _PREFIX_EXP.items()}
_PREFIX_FACTOR["μ"] = 1e-6  # Greek mu alias for 'u'

# 12.34 / 4.7k / .5u / 1e3 / 2.2 kΩ
_NUM_RE = re.compile(
    r"^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*([pnumμkMGT]?)\s*(.*)$"
)


def parse_eng(text) -> float:
    """Parse an engineering string like ``'4.7k'`` or ``'2.2 uF'`` to a float.

    Raises :class:`ValueError` when the text cannot be read as a number.
    Trailing text is only accepted when it follows an SI prefix character
    (so ``'2.2 kΩ'`` is fine but ``'4.7x'`` is rejected).
    """
    if text is None:
        raise ValueError("Empty value")
    match = _NUM_RE.match(str(text))
    if not match:
        raise ValueError(f"Not a valid number: {text!r}")
    mantissa, prefix, tail = match.groups()
    if tail and not prefix:
        raise ValueError(f"Not a valid number: {text!r}")
    try:
        value = float(mantissa)
    except ValueError:
        raise ValueError(f"Not a valid number: {text!r}") from None
    return value * _PREFIX_FACTOR.get(prefix, 1.0)


def format_eng(value, unit: str = "", sig: int = 3) -> str:
    """Format a number in engineering notation with an SI prefix.

    >>> format_eng(4700, "Ω")
    '4.70 kΩ'
    >>> format_eng(0.0255, "A")
    '25.5 mA'
    """
    if value is None:
        return ""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return str(value)

    if value == 0.0:
        if unit:
            return f"0 {unit}"
        return "0"

    sign = "-" if value < 0 else ""
    magnitude = abs(value)
    exp = int(math.floor(math.log10(magnitude) / 3.0) * 3)
    exp = max(min(exp, 12), -12)
    prefix = _PREFIX_EXP[exp]
    mantissa = magnitude / (10.0 ** exp)
    digits = int(math.floor(math.log10(mantissa)))  # 0..2
    decimals = max(0, sig - (digits + 1))
    # Guard against rounding e.g. 999.9 -> "1000."
    if round(mantissa, decimals) >= 1000.0:
        mantissa /= 1000.0
        exp += 3
        prefix = _PREFIX_EXP.get(exp, "")
        decimals = max(0, sig - 1)
    number = f"{sign}{mantissa:.{decimals}f}"
    if unit:
        return f"{number} {prefix}{unit}"
    return f"{number}{prefix}"
