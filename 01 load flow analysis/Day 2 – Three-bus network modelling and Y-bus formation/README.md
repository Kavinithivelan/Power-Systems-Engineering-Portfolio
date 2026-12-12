# Day 2 — Network Modelling, Per-Unit System and Y-Bus

## Objective
Build a three-bus radial network, convert line impedances into per-unit values and construct the bus-admittance matrix. This network is reused for subsequent load-flow and voltage studies.

## Network data
| Parameter | Value |
|---|---:|
| Topology | Radial: 1–2–3 |
| Nominal line-to-line voltage | 20 kV |
| Three-phase base power | 100 MVA |
| Frequency | 50 Hz |
| Slack bus | Bus 1 |
| Bus 2 load | 1 MW + j0.3 MVAr |
| Bus 3 load | 2 MW + j0.5 MVAr |
| Line 1–2 length | 5 km |
| Line 2–3 length | 3 km |
| R per km | 0.4 Ω/km |
| X per km | 0.3 Ω/km |
| Shunt capacitance | Neglected |

## Engineering purpose
Per-unit quantities simplify calculations across power-system voltage levels. Y-bus expresses the nodal current-voltage relationship:
\[
\mathbf I_{bus}=\mathbf Y_{bus}\mathbf V_{bus}
\]

## Base quantities
\[
Z_{base}=\frac{V_{base}^2}{S_{base}}
=\frac{(20\text{ kV})^2}{100\text{ MVA}}=4\ \Omega
\]
\[
I_{base}=\frac{S_{base}}{\sqrt3V_{base}}
=2.887\text{ kA}
\]

## Line impedance calculations
Line 1–2:
\[
Z_{12}=5(0.4+j0.3)=2+j1.5\ \Omega
\]
\[
Z_{12,pu}=\frac{2+j1.5}{4}=0.5+j0.375\ pu
\]

Line 2–3:
\[
Z_{23}=3(0.4+j0.3)=1.2+j0.9\ \Omega
\]
\[
Z_{23,pu}=\frac{1.2+j0.9}{4}=0.3+j0.225\ pu
\]

## Branch admittances
\[
y_{12}=\frac{1}{0.5+j0.375}=1.28-j0.96\ pu
\]
\[
y_{23}=\frac{1}{0.3+j0.225}=2.133333-j1.6\ pu
\]

## Y-bus matrix (per unit)
\[
\mathbf Y_{bus}=
\begin{bmatrix}
1.28-j0.96 & -1.28+j0.96 & 0\\
-1.28+j0.96 & 3.413333-j2.56 & -2.133333+j1.6\\
0 & -2.133333+j1.6 & 2.133333-j1.6
\end{bmatrix}
\]

Equivalent matrix in siemens:
\[
\begin{bmatrix}
0.32-j0.24 & -0.32+j0.24 & 0\\
-0.32+j0.24 & 0.853333-j0.64 & -0.533333+j0.4\\
0 & -0.533333+j0.4 & 0.533333-j0.4
\end{bmatrix}\ S
\]

## Y-bus interpretation
- Diagonal element: sum of admittances connected to that bus, including shunts when present.
- Off-diagonal element: negative sum of admittances directly connecting the two buses.
- No direct branch between buses 1 and 3, so Y13 = Y31 = 0.
- The reciprocal network has a symmetric Y-bus.
- With no shunt elements, each row sums to zero.

## Implementation
Use Python/pandapower for the network model and MATLAB for Y-bus construction/verification. Run using the actual script names, for example:
```bash
python code/day2_network_model.py
```
```matlab
run('code/day2_ybus.m')
```

## Validation checklist
- [ ] Bus connectivity is 1–2–3.
- [ ] Bus 1 is the slack bus.
- [ ] Line impedance equals length × per-kilometre impedance.
- [ ] Voltage and power bases are consistent.
- [ ] Diagonal Y-bus entries equal the sum of incident admittances.
- [ ] Off-diagonal entries have the correct negative sign.
- [ ] Y13 and Y31 are zero.
- [ ] Matrix symmetry and row-sum checks pass under the stated assumptions.