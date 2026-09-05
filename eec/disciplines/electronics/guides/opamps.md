# Op-Amp Topologies Reference

Common circuits, gains, and gotchas. In every diagram **Rf** is the feedback
resistor and **R1** the input/ground resistor.

## Voltage follower (buffer)

- Gain **G = 1**
- Very high input impedance, very low output impedance
- Use to isolate a source from a load

## Non-inverting amplifier

![Non-inverting amplifier](../assets/opamp_noninverting.svg)

- Gain **G = 1 + Rf / R1**
- Output in phase with input
- Input impedance ≈ op-amp input impedance (very high)
- Example: R1 = 1 kΩ, Rf = 9 kΩ → G = 10

## Inverting amplifier

![Inverting amplifier](../assets/opamp_inverting.svg)

- Gain **G = −Rf / R1**  (inverts phase)
- Input impedance ≈ R1 (loads the source)
- Equal-R: Rf = R1 gives a −1 buffer (inverter)
- For a given gain the input resistor sets how hard the source is loaded

## Difference (differential) amplifier

![Differential amplifier](../assets/opamp_differential.svg)

With R3 = R1 and R4 = Rf:

- **Vout = (Rf / R1) · (V2 − V1)**
- Rejects common-mode voltage on V1 and V2
- Use matched (e.g. 0.1 %) resistors for good CMRR

## Inverting summing amplifier

- **Vout = −Rf · (V1/R1 + V2/R2 + V3/R3)**
- If all input resistors equal R: **Vout = −(Rf/R) · (V1 + V2 + V3)**

## Integrator

- **Vout = −(1 / (R·C)) · ∫ Vin dt**
- The capacitor is in the feedback path; resistor at the input
- Add a parallel resistor across C to prevent DC drift (sets low-frequency gain)

## Schmitt trigger (inverting, with hysteresis)

- Upper threshold: **Vt+ = Vref·(R1/(R1+R2)) + Vsat+·(R2/(R1+R2))**
- Lower threshold: **Vt− = Vref·(R1/(R1+R2)) + Vsat−·(R2/(R1+R2))**
- Hysteresis width ≈ (Vsat+ − Vsat−) · R2 / (R1 + R2)

## Practical reminders

- Output swings only between the supply rails; check headroom against the
  op-amp's output swing spec (e.g. "rail-to-rail").
- Real op-amps have input bias current, offset voltage and finite gain-bandwidth.
- Gain × bandwidth is constant: a G = 100 stage only reaches f/100 of the
  unity-gain bandwidth.
- Decouple supply pins with 100 nF close to the chip.
- For precision, watch the input common-mode range — both inputs must stay
  inside it.
