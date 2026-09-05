"""Preferred-number (IEC 60063) series: E6, E12, E24, E48, E96. Pure, no Qt."""
from __future__ import annotations

import math

from eec.lib import units

# Canonical base values (rounded preferred numbers). E6/E12/E24 have two
# significant digits; E48/E96 have three.
E_SERIES = {
    "E6": [10, 15, 22, 33, 47, 68],
    "E12": [10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82],
    "E24": [
        10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30,
        33, 36, 39, 43, 47, 51, 56, 62, 68, 75, 82, 91,
    ],
    "E48": [
        100, 105, 110, 115, 121, 127, 133, 140, 147, 154, 162, 169,
        178, 187, 196, 205, 215, 226, 237, 249, 261, 274, 287, 301,
        316, 332, 348, 365, 383, 402, 422, 442, 464, 487, 511, 536,
        562, 590, 619, 649, 681, 715, 750, 787, 825, 866, 909, 953,
    ],
    "E96": [
        100, 102, 105, 107, 110, 113, 115, 118, 121, 124, 127, 130,
        133, 137, 140, 143, 147, 150, 154, 158, 162, 165, 169, 174,
        178, 182, 187, 191, 196, 200, 205, 210, 215, 221, 226, 232,
        237, 243, 249, 255, 261, 267, 274, 280, 287, 294, 301, 309,
        316, 324, 332, 340, 348, 357, 365, 374, 383, 392, 402, 412,
        422, 432, 442, 453, 464, 475, 487, 499, 511, 523, 536, 549,
        562, 576, 590, 604, 619, 634, 649, 665, 681, 698, 715, 732,
        750, 768, 787, 806, 825, 845, 866, 887, 909, 931, 953, 976,
    ],
}

TOLERANCE = {"E6": 20, "E12": 10, "E24": 5, "E48": 2, "E96": 1}
SERIES_NAMES = list(E_SERIES)

# Decade choices exposed in the reference table UI.
DECADES = [
    ("1 Ω", 0), ("10 Ω", 1), ("100 Ω", 2), ("1 kΩ", 3),
    ("10 kΩ", 4), ("100 kΩ", 5), ("1 MΩ", 6), ("10 MΩ", 7),
]


def mantissas(series: str) -> list:
    """Normalize base values to [1, 10) so they multiply cleanly per decade."""
    return [base / (10.0 ** (len(str(base)) - 1)) for base in E_SERIES[series]]


def values_for_decade(series: str, exponent: int) -> list:
    """Preferred values covering 10**exp .. 10**(exp+1)."""
    return [mantissa * (10.0 ** exponent) for mantissa in mantissas(series)]


def nearest(value: float, series: str = "E24") -> float:
    """Closest preferred value from ``series`` to ``value``.

    Searches the value's own decade plus the start of the next decade, so a
    target just above the top of a decade picks the next decade's first value.
    """
    if value <= 0:
        raise ValueError("value must be positive")
    exponent = math.floor(math.log10(value))
    candidates = [m * (10.0 ** exponent) for m in mantissas(series)]
    candidates.append(10.0 ** (exponent + 1))
    return min(candidates, key=lambda v: abs(v - value))


def label(value: float) -> str:
    """Human label such as '4.70 kΩ'."""
    return units.format_eng(value, "Ω", sig=3)
