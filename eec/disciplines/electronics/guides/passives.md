# Passive Components Cheat Sheet

Quick reference for resistors, capacitors and inductors.

## Preferred (E-series) values

Standard-value resistors/capacitors are chosen from preferred-number series.
The series dictates the number of values per decade and the tolerance.

- **E6**  – 20% – 6 values/decade
- **E12** – 10% – 12 values/decade
- **E24** – 5%  – 24 values/decade
- **E48** – 2%  – 48 values/decade
- **E96** – 1%  – 96 values/decade

E12 series: 10 12 15 18 22 27 33 39 47 56 68 82
(× 1, 10, 100, 1 k, 10 k, 100 k, 1 M ... ohms)

> Pick the *next higher* standard value when a calculated value is between steps.

## Resistor color codes

Band order: **digit, digit [, digit], multiplier, tolerance [, tempco]**

- 4 band: 2 digits + multiplier + tolerance
- 5 band: 3 digits + multiplier + tolerance (1 % and tighter)
- 6 band: adds temperature coefficient

| Color | Digit | Multiplier | Tolerance |
| ----- | ----- | ---------- | --------- |
| black | 0 | ×1 | — |
| brown | 1 | ×10 | ±1 % |
| red   | 2 | ×100 | ±2 % |
| orange| 3 | ×1 k | — |
| yellow| 4 | ×10 k | — |
| green | 5 | ×100 k | ±0.5 % |
| blue  | 6 | ×1 M | ±0.25 % |
| violet| 7 | ×10 M | ±0.1 % |
| grey  | 8 | — | ±0.05 % |
| white | 9 | — | — |
| gold  | — | ×0.1 | ±5 % |
| silver| — | ×0.01 | ±10 % |

Examples: **brown-black-red-gold** = 10 × 100 = 1 kΩ ±5 %.
**red-violet-orange-gold** = 27 × 1 k = 27 kΩ ±5 %.

## Resistor combinations

- Series: **Rs = R1 + R2 + …**
- Parallel (2): **Rp = (R1·R2) ÷ (R1 + R2)**
- Parallel (n equal R): **Rp = R ÷ n**
- Rule of thumb: two parallel resistors are always **less than the smaller**.

## Capacitor body codes

Most small caps use picofarads with a 3-digit code:

- 1st two digits = value, 3rd digit = number of zeros (in pF)
- **104** = 10 × 10⁴ pF = 100 nF
- **223** = 22 nF, **471** = 470 pF
- A letter may give tolerance: **J** ±5 %, **K** ±10 %, **M** ±20 %

Capacitor unit ladder:

1 nF = 1000 pF · 1 µF = 1000 nF · 1 mF = 1000 µF · 1 F = 1000 mF

## Inductors

Inductor unit ladder:

1 mH = 1000 µH · 1 µH = 1000 nH · 1 nH = 1000 pH

Core color dots (axial RF chokes) follow the same digit/multiplier scheme as
resistors but in microhenries.

## RC / RL basics

- Time constant: **τ = R·C** seconds (63 % of final value at one τ)
- RC cutoff: **fc = 1 ÷ (2π·R·C)**
- RL cutoff: **fc = R ÷ (2π·L)**
- Full charge/discharge is reached after ≈ 5τ.
