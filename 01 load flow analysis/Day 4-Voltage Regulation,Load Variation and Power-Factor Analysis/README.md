# Day 4 – Voltage Regulation, Load Variation and Power-Factor Analysis

## Project overview

This project studies how changes in active and reactive load affect the voltage profile, current demand, power factor and feeder losses of a three-bus radial distribution network. The network model is based on the system developed during Days 2 and 3.

## Learning objectives

- Explain voltage drop in a radial feeder and identify the role of resistance, reactance and load power factor.
- Calculate voltage regulation using a clearly stated reference voltage.
- Evaluate the impact of load variation on current, apparent power and losses.
- Compare operating conditions at different lagging power factors.
- Identify practical voltage-control methods used in distribution systems.
- Use Python and pandapower to perform load-flow studies and export results.

## Network data

| Parameter | Value |
|---|---:|
| Nominal line-to-line voltage | 20 kV |
| System base power | 100 MVA |
| Frequency | 50 Hz |
| Bus 1 | Slack bus |
| Bus 2 load | 1 MW + j0.3 MVAr |
| Bus 3 load | 2 MW + j0.5 MVAr |
| Line 1–2 length | 5 km |
| Line 2–3 length | 3 km |
| Line resistance | 0.4 Ω/km |
| Line reactance | 0.3 Ω/km |
| Shunt capacitance | Neglected |

The total baseline load is:

\[
P=3\text{ MW},\qquad Q=0.8\text{ MVAr}
\]

\[
S=\sqrt{P^2+Q^2}\approx3.1048\text{ MVA}
\]

\[
PF=\frac{P}{S}\approx0.9663\text{ lagging}
\]

## Concepts and equations

### 1. Approximate three-phase voltage drop

For a balanced feeder, a commonly used approximate line-to-line voltage-drop expression is:

\[
\Delta V_{LL}\approx\sqrt{3}I(R\cos\phi+X\sin\phi)
\]

where R and X are the per-phase feeder resistance and reactance, and the load is lagging. This is an approximation; a full AC load-flow solution should be used for detailed network studies.

### 2. Voltage regulation

Using the full-load receiving-end voltage as the denominator:

\[
VR(\%)=\frac{V_{NL}-V_{FL}}{V_{FL}}\times100
\]

Always state the denominator convention when comparing results. Do not confuse voltage regulation with percentage deviation from nominal voltage.

### 3. Power factor and reactive power

\[
PF=\frac{P}{S},\qquad S=\sqrt{P^2+Q^2}
\]

\[
Q=P\tan(\cos^{-1}PF)
\]

For fixed active power and voltage, lower power factor generally means higher current.

### 4. Three-phase copper losses

\[
P_{loss}=3I^2R
\]

If current changes by a factor k while resistance remains constant, the approximate copper-loss ratio is \(k^2\).

## Studies to perform

### A. Load-variation study

Vary both bus loads proportionally while maintaining their original power factors. The planned load multipliers are:

`0.5, 0.75, 1.0, 1.25, 1.5, 2.0`

Record bus voltage magnitudes, source power, line current and active losses for each case.

### B. Power-factor study

Maintain total active power at 3 MW and study the following lagging power factors:

`1.00, 0.95, 0.90, 0.85`

Distribute reactive demand between Bus 2 and Bus 3 in proportion to their active loads. Record bus voltages, source reactive power, current and losses.

### C. Voltage-regulation study

Compare the no-load and full-load receiving-end voltages using the same network model and a clearly defined no-load case. Record the voltage-regulation calculation and the convention used.

## Software and implementation

- Python 3
- pandapower
- NumPy
- pandas
- Matplotlib
- MATLAB (for supporting network calculations or independent checks, where used)

Run the Day 4 Python program from the Day 4 project root:

```bash
python code/day4_voltage_analysis.py
```

Discuss:

1. Which bus experiences the largest voltage reduction as load increases?
2. How does increasing load affect feeder current and copper losses?
3. How does reducing lagging power factor affect current and voltage profile?
4. Does the simulated result agree with the approximate voltage-drop relationship?
5. Are any bus voltages outside the limits specified for the study?

## Engineering applications

The methods in this study are used for:

- Distribution-feeder planning and loading assessments.
- Industrial load connection studies.
- Voltage-profile and voltage-regulation investigations.
- Preliminary evaluation of power-factor correction.
- Comparing operating scenarios before equipment upgrades.
- Identifying feeders that may require voltage support or reinforcement.

## Validation checklist

- [ ] Confirm bus numbering and load allocation.
- [ ] Confirm line lengths and impedance units.
- [ ] Confirm voltage and power bases.
- [ ] Confirm the load-flow solver converged for every case.
- [ ] Check that no-load and full-load conditions are defined consistently.
- [ ] Verify voltage-regulation denominator.
- [ ] Check that the reported losses are the sum of line active losses.
- [ ] Compare trends against engineering expectations.
- [ ] Save actual CSV outputs and figures.

