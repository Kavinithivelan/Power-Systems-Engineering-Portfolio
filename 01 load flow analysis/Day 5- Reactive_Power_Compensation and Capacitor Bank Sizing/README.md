# Day 5 – Reactive Power Compensation and Capacitor Bank Sizing

## Project overview

This project investigates shunt-capacitor compensation in a three-bus radial distribution network. It compares uncompensated and compensated operating conditions, with particular attention to bus voltages, upstream reactive-power demand, power factor and feeder active losses.

## Learning objectives

- Explain why inductive loads draw lagging reactive power.
- Explain how shunt capacitors supply leading reactive power locally.
- Calculate the required capacitor-bank rating for a target power factor.
- Compare capacitor-bank placement at different buses.
- Evaluate the effects of compensation on voltage profile, source reactive power and line losses.
- Identify overcompensation, harmonic resonance and switching concerns.
- Validate a power-flow model using Python and pandapower.

## Network data

The three-bus network is carried forward from Days 2–4.

| Parameter | Value |
|---|---:|
| Nominal line-to-line voltage | 20 kV |
| System base power | 100 MVA |
| Frequency | 50 Hz |
| Bus 1 | Slack bus, 1.0 pu |
| Bus 2 load | 1 MW + j0.3 MVAr |
| Bus 3 load | 2 MW + j0.5 MVAr |
| Line 1–2 length | 5 km |
| Line 2–3 length | 3 km |
| Line resistance | 0.4 Ω/km |
| Line reactance | 0.3 Ω/km |
| Shunt capacitance of lines | Neglected |

Baseline load:

\[
P=3\text{ MW},\qquad Q=0.8\text{ MVAr}
\]

\[
PF=\frac{3}{\sqrt{3^2+0.8^2}}\approx0.9663
\]

## Theory

### 1. Reactive-power balance

For an inductive load compensated by a shunt capacitor:

\[
Q_{source}=Q_L-Q_C
\]

The capacitor supplies part of the load's reactive-power requirement locally. It does not directly reduce the active power required by the industrial process.

### 2. Capacitor-bank sizing

For active power P, initial power factor \(PF_1\), and target power factor \(PF_2\):

\[
Q_C=P(\tan\phi_1-\tan\phi_2)
\]

where:

\[
\phi_1=\cos^{-1}(PF_1),\qquad
\phi_2=\cos^{-1}(PF_2)
\]

Use consistent units: kW gives kVAr; MW gives MVAr.

### 3. Effect on current and losses

For a balanced three-phase load:

\[
I=\frac{P}{\sqrt{3}V_{LL}PF}
\]

At approximately constant active power and voltage, improving power factor reduces current. Feeder copper losses are:

\[
P_{loss}=3I^2R
\]

The actual network response should be obtained from load-flow analysis because bus voltage and capacitor output may change with operating conditions.

### 4. Capacitor connection

For a balanced three-phase bank, with line-to-line voltage \(V_L\) and angular frequency \(\omega=2\pi f\):

Star connection, capacitance per phase:

\[
Q_C=\omega C_Y V_L^2
\]

Delta connection, capacitance per phase:

\[
Q_C=3\omega C_\Delta V_L^2
\]

Thus, for equal total reactive power and line voltage:

\[
C_Y=3C_\Delta
\]

## Worked capacitor-sizing example

Given:

- Active power = 2 MW
- Initial power factor = 0.80 lagging
- Target power factor = 0.95 lagging

Initial reactive power:

\[
Q_1=P\tan(\cos^{-1}0.8)=2(0.75)=1.5\text{ MVAr}
\]

Target reactive power:

\[
Q_2=2\tan(\cos^{-1}0.95)\approx0.6574\text{ MVAr}
\]

Required capacitor rating:

\[
Q_C=1.5-0.6574
\]

\[
\boxed{Q_C\approx0.8426\text{ MVAr}=842.6\text{ kVAr}}
\]

This is a theoretical sizing result. Final equipment selection must consider standard bank steps, voltage rating, harmonics, switching, protection and operating load variation.

## Compensation study for the three-bus network

The baseline network has:

\[
P=3\text{ MW},\quad Q=0.8\text{ MVAr}
\]

The target power factor is 0.98 lagging.

\[
Q_C=0.8-3\tan(\cos^{-1}0.98)
\]

\[
\boxed{Q_C\approx0.1909\text{ MVAr}=190.9\text{ kVAr}}
\]

This is the theoretical compensation estimate at the baseline operating point. A shunt capacitor's reactive output is voltage-dependent, so the load-flow result may not equal the theoretical target exactly.

## Cases to compare

1. No capacitor bank.
2. Entire capacitor bank at Bus 2.
3. Entire capacitor bank at Bus 3.
4. Half the bank at Bus 2 and half at Bus 3.

For each case, compare:

- Bus 2 and Bus 3 voltage magnitudes.
- Slack-source active and reactive power.
- Source power factor.
- Total line active losses.
- Load-flow convergence status.

Do not assume that the highest bus voltage or power factor alone identifies the best design. Check for leading power factor, overvoltage, current limits and practical switching requirements.

## Software and implementation

- Python 3
- pandapower
- NumPy
- pandas
- Matplotlib

Run from the Day 5 project root:

```bash
python code/day5_capacitor_compensation.py
```

## Engineering interpretation

After running the cases, answer:

1. Which capacitor placement gives the highest Bus 3 voltage?
2. Which placement gives the lowest total line active losses?
3. How much does source reactive-power demand change?
4. Does the source power factor remain lagging, or does any case become leading?
5. Does compensation improve both bus voltages?
6. Does the result support the expectation that downstream compensation can reduce reactive current in more of the feeder?
7. Is the selected compensation suitable at light load, or would switched stages be needed?

## Design considerations and risks

### Overcompensation

If capacitor output exceeds inductive reactive demand, the source may see leading power factor and the bus voltage may rise. Variable loads often require staged or automatically switched banks.

### Harmonics and resonance

Capacitors can interact with system inductance. A harmonic study may be required before installation. Detuned banks or harmonic filters may be needed where harmonic levels are significant.

### Switching and protection

A practical design must consider capacitor-duty switching devices, inrush and switching transients, overcurrent protection, discharge provisions, isolation, earthing and manufacturer requirements.

### Placement

- Individual compensation: near a particular motor or load.
- Group compensation: at a distribution panel serving a group of loads.
- Central compensation: at a main bus or substation.

The best location depends on the network, load profile, losses, voltage constraints, harmonics, switching and lifecycle cost.

## Validation checklist

- [ ] Confirm the base three-bus model matches the earlier project.
- [ ] Confirm capacitive shunt sign convention in pandapower.
- [ ] Confirm all load-flow cases converge.
- [ ] Confirm the capacitor is connected to the intended bus.
- [ ] Confirm total installed capacitor rating in each case.
- [ ] Compare source reactive power and source power factor.
- [ ] Compare total line active losses.
- [ ] Check bus voltages and leading/lagging operation.
- [ ] Save the actual CSV and graph outputs.
- [ ] Record any warnings, model changes or solver errors.

