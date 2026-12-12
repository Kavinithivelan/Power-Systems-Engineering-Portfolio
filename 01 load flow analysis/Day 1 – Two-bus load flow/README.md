# Day 1 — Power System Modelling Fundamentals

## Objective
Create a basic two-bus power-system model in Python/pandapower, run a load-flow calculation and interpret the resulting bus voltages, line loading and losses.

## Engineering purpose
A network model represents buses, sources, loads and branches mathematically. Engineers use it to predict operating conditions before connecting new loads, changing equipment or expanding a feeder. The two-bus case introduces the modelling workflow used in later load-flow and planning studies.

## Model structure
- Bus 1: slack/reference source bus.
- Bus 2: load bus.
- One line connecting the buses.
- One load represented by active power P and reactive power Q.

| Parameter | Value |
|---|---|
| Number of buses | 2 |
| Slack bus | Bus 1 |
| Load bus | Bus 2 |
| Nominal voltage | `[from script]` |
| Load active power | `[from script]` |
| Load reactive power | `[from script]` |
| Line impedance / length | `[from script]` |

## Core equations
Three-phase complex power:
\[
S=P+jQ,\qquad |S|=\sqrt{P^2+Q^2}
\]
Power factor:
\[
PF=\frac{P}{|S|}=\cos\phi
\]
Balanced three-phase line current:
\[
I_L=\frac{|S|}{\sqrt3 V_{LL}}
\]

The slack bus establishes the voltage-angle reference and balances the real and reactive power mismatch, including network losses.

## Implementation
Run the script from the project root, using its actual filename. Example:
```bash
python day1_two_bus_loadflow.py
```

## Engineering interpretation
- Explain the voltage difference between the source and load buses using line impedance and load current.
- Check that power flows in the expected direction.
- Check whether losses are plausible for the model.
- Identify the quantities an engineer would monitor on a real feeder: bus voltage, line current/loading, active/reactive power flow and losses.

## Validation checklist
- [ ] Correct bus voltage levels and bus connectivity.
- [ ] Slack bus correctly assigned.
- [ ] P and Q entered with consistent units.
- [ ] Line length and impedance units checked.
- [ ] Load flow converges.
- [ ] Voltage and loading results are physically plausible.
- [ ] Actual output files are saved.