# Filter Design Notes

Quick facts for passive and active filters.

## Slope / roll-off

- 1st-order filter: **−20 dB/decade** (−6 dB/octave)
- 2nd-order filter: **−40 dB/decade** (−12 dB/octave)
- 3rd order: −60 dB/decade, and so on.

Decibel facts:

- −3 dB ≈ 0.707× voltage (the standard cutoff point)
- 6 dB/octave = 20 dB/decade
- +20 dB/decade is +2× frequency per octave

## First-order low-pass (RC)

![RC low-pass](../assets/rc.svg)

- **fc = 1 ÷ (2π·R·C)**
- Above fc the gain falls at −20 dB/decade
- Choose C first (standard value), then R = 1 ÷ (2π·fc·C)

## First-order high-pass (CR)

- Same cutoff: **fc = 1 ÷ (2π·R·C)**
- Passes high frequencies; −20 dB/decade below fc

## RL first order

- **fc = R ÷ (2π·L)** — series R-L or parallel R-L with the same formula

## Second-order active low-pass (Sallen-Key)

![Sallen-Key low-pass](../assets/sallenkey_lp.svg)

Equal-component form (C1 = C2 = C, R1 = R2 = R):

- **R = 1 ÷ (2π·fc·C)**  (ideal)
- Pick the nearest E-series value, then recompute the actual fc.

Butterworth (maximally flat, Q = 0.707) needs gain **K = 1.586**:

- **Rf / Rg = 0.586** (with K = 1 + Rf/Rg)
- e.g. Rg = R and Rf = 0.586·R (nearest E96)

Other responses use a different Q:

| Response | Q |
| -------- | - |
| Bessel  | 0.577 |
| Butterworth | 0.707 |
| 0.5 dB Chebyshev | 0.864 |
| 1 dB Chebyshev | 0.957 |

For an equal-component Sallen-Key (R1 = R2, C1 = C2) the gain must equal
**K = 3 − 1/Q** to realize the listed Q.

## LC resonance

- Resonant: **f0 = 1 ÷ (2π·√(L·C))**
- At resonance, inductive and capacitive reactances cancel: XL = XC.
- Characteristic impedance **Z0 = √(L ÷ C)**.

## Impedance / reactance

- Capacitive reactance: **Xc = 1 ÷ (2π·f·C)**
- Inductive reactance: **Xl = 2π·f·L**
- Capacitors block DC; inductors pass DC.
