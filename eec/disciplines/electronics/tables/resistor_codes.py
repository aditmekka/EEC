"""Resistor marking decoders: color bands and SMD codes. Pure, no Qt."""
from __future__ import annotations

import math
import re

# Color key -> (digit value for band, multiplier exponent, tolerance %, tempco ppm/K)
DIGIT_COLORS = ["black", "brown", "red", "orange", "yellow",
                "green", "blue", "violet", "grey", "white"]
VALUE_OF = {color: i for i, color in enumerate(DIGIT_COLORS)}
MULTIPLIER_OF = {"black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4,
                 "green": 5, "blue": 6, "violet": 7, "grey": 8, "white": 9,
                 "gold": -1, "silver": -2}
TOLERANCE_PCT = {"brown": 1, "red": 2, "green": 0.5, "blue": 0.25,
                 "violet": 0.1, "grey": 0.05, "gold": 5, "silver": 10}
TOLERANCE_COLOR = {1: "brown", 2: "red", 0.5: "green", 0.25: "blue",
                   0.1: "violet", 0.05: "grey", 5: "gold", 10: "silver", 20: None}
TEMPCO_OF = {"black": 250, "brown": 100, "red": 50, "orange": 15,
             "yellow": 25, "blue": 10, "violet": 5, "grey": 1}

# Hexadecimal swatches for UI chips.
COLOR_HEX = {
    "black": "#000000", "brown": "#7a4a2b", "red": "#d64545", "orange": "#f08c00",
    "yellow": "#f2c94c", "green": "#3aa76d", "blue": "#2f7fe0", "violet": "#9b51e0",
    "grey": "#9aa3b2", "gray": "#9aa3b2", "white": "#ffffff",
    "gold": "#c9a227", "silver": "#c0c0c0",
}


def decode_color_bands(bands):
    """Decode a 4/5/6-band resistor.

    Returns ``(ohms, tolerance_pct, tempco_ppm_per_K_or_None)``.
    ``bands`` is a list of color names (lower case).
    """
    bands = [b.strip().lower() for b in bands]
    n = len(bands)
    if n not in (4, 5, 6):
        raise ValueError("Expected 4, 5 or 6 color bands")

    digit_count = {4: 2, 5: 3, 6: 3}[n]
    digits = []
    for color in bands[:digit_count]:
        if color not in VALUE_OF:
            raise ValueError(f"“{color}” is not a valid digit band")
        digits.append(VALUE_OF[color])
    multiplier = bands[digit_count]
    if multiplier not in MULTIPLIER_OF:
        raise ValueError(f"“{multiplier}” is not a valid multiplier band")

    tolerance_color = bands[digit_count + 1]
    if tolerance_color not in TOLERANCE_PCT:
        raise ValueError(f"“{tolerance_color}” is not a valid tolerance band")

    value = _digits_to_int(digits) * (10.0 ** MULTIPLIER_OF[multiplier])
    tolerance = TOLERANCE_PCT[tolerance_color]
    tempco = None
    if n == 6:
        tempco_color = bands[5]
        tempco = TEMPCO_OF.get(tempco_color)
    return value, tolerance, tempco


def encode_color_bands(value: float, tolerance: float = 5, band_count: int = 4,
                       tempco_color: str = "brown"):
    """Convert a resistance to color names.

    ``value`` in ohms. Returns a list of color names whose length equals
    ``band_count`` (including tolerance, and temperature coefficient for 6 bands).
    """
    if value <= 0:
        raise ValueError("Resistance must be positive")
    if band_count not in (4, 5, 6):
        raise ValueError("band_count must be 4, 5 or 6")

    sig_digits = 2 if band_count == 4 else 3
    exponent = math.floor(math.log10(value)) - (sig_digits - 1)
    mantissa = int(round(value / (10.0 ** exponent)))
    while mantissa >= 10 ** sig_digits:
        mantissa = int(round(mantissa / 10))
        exponent += 1
    while mantissa < 10 ** (sig_digits - 1):
        mantissa *= 10
        exponent -= 1

    digits = [int(d) for d in str(mantissa).zfill(sig_digits)[-sig_digits:]]
    colors = [DIGIT_COLORS[d] for d in digits]

    multiplier_color = _color_for_exponent(exponent)
    if multiplier_color is None:
        raise ValueError("Multiplier out of color-code range")
    colors.append(multiplier_color)

    tolerance_color = TOLERANCE_COLOR.get(tolerance)
    if tolerance_color is None:
        tolerance_color = "none"
    colors.append(tolerance_color if tolerance_color != "none" else "none")

    if band_count == 6:
        colors.append(tempco_color if tempco_color in TEMPCO_OF else "brown")
    return colors


def _digits_to_int(digits) -> int:
    value = 0
    for d in digits:
        value = value * 10 + d
    return value


def _color_for_exponent(exponent: int):
    inverse = {v: k for k, v in MULTIPLIER_OF.items()}
    return inverse.get(exponent)


# --------------------------------------------------------------------------
# SMD resistor codes
# --------------------------------------------------------------------------
_EIA96 = {
    1: 100, 2: 102, 3: 105, 4: 107, 5: 110, 6: 113, 7: 115, 8: 118, 9: 121, 10: 124,
    11: 127, 12: 130, 13: 133, 14: 137, 15: 140, 16: 143, 17: 147, 18: 150, 19: 154,
    20: 158, 21: 162, 22: 165, 23: 169, 24: 174, 25: 178, 26: 182, 27: 187, 28: 191,
    29: 196, 30: 200, 31: 205, 32: 210, 33: 215, 34: 221, 35: 226, 36: 232, 37: 237,
    38: 243, 39: 249, 40: 255, 41: 261, 42: 267, 43: 274, 44: 280, 45: 287, 46: 294,
    47: 301, 48: 309, 49: 316, 50: 324, 51: 332, 52: 340, 53: 348, 54: 357, 55: 365,
    56: 374, 57: 383, 58: 392, 59: 402, 60: 412, 61: 422, 62: 432, 63: 442, 64: 453,
    65: 464, 66: 475, 67: 487, 68: 499, 69: 511, 70: 523, 71: 536, 72: 549, 73: 562,
    74: 576, 75: 590, 76: 604, 77: 619, 78: 634, 79: 649, 80: 665, 81: 681, 82: 698,
    83: 715, 84: 732, 85: 750, 86: 768, 87: 787, 88: 806, 89: 825, 90: 845, 91: 866,
    92: 887, 93: 909, 94: 931, 95: 953, 96: 976,
}
_EIA96_MULT = {"X": 0.1, "Y": 0.01, "A": 1, "B": 10, "C": 100,
               "D": 1000, "E": 10000, "F": 100000}


def decode_smd(mark: str) -> float:
    """Decode an SMD resistor marking to ohms.

    Supports 3-digit, 4-digit, R/K/M decimal, and EIA-96 (1%) styles.
    """
    m = (mark or "").strip()
    if not m:
        raise ValueError("Empty marking")

    # R/K/M decimal style: 4R7, R47, 47R, 4K7, 47K, 2M2 ...
    decimal = re.fullmatch(r"(\d*)([RKM])(\d*)", m, re.IGNORECASE)
    if decimal:
        whole, letter, frac = decimal.groups()
        factor = {"R": 1.0, "K": 1e3, "M": 1e6}[letter.upper()]
        whole_v = float(whole) if whole else 0.0
        frac_v = float(frac) / (10.0 ** len(frac)) if frac else 0.0
        return (whole_v + frac_v) * factor

    if re.fullmatch(r"\d{3}", m):
        return (int(m[0]) * 10 + int(m[1])) * (10.0 ** int(m[2]))
    if re.fullmatch(r"\d{4}", m):
        return (int(m[0]) * 100 + int(m[1]) * 10 + int(m[2])) * (10.0 ** int(m[3]))

    eia = re.fullmatch(r"(\d{2})([A-Za-z])", m)
    if eia:
        code = int(eia.group(1))
        letter = eia.group(2).upper()
        if code not in _EIA96 or letter not in _EIA96_MULT:
            raise ValueError(f"Unknown EIA-96 code “{m}”")
        return _EIA96[code] * _EIA96_MULT[letter]

    raise ValueError(f"Unrecognized SMD marking “{mark}”")
