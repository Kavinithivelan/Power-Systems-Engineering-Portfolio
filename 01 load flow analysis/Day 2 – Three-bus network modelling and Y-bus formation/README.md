# Day 2 – Three-Bus Power System Network Modelling and Y-Bus Formation

## Overview
A balanced three-bus radial feeder is modelled using Python/pandapower. Line impedances are calculated, converted to per unit, and used to form the bus-admittance matrix. MATLAB is used for independent Y-bus verification.

## Network specifications
| Parameter | Value |
|---|---:|
| Nominal voltage | 20 kV |
| Base apparent power | 100 MVA |
| Frequency | 50 Hz |
| Bus 1 | Slack bus |
| Bus 2 load | 1 MW + j0.3 MVAr |
| Bus 3 load | 2 MW + j0.5 MVAr |
| Line 1–2 length | 5 km |
| Line 2–3 length | 3 km |
| Resistance | 0.4 Ω/km |
| Reactance | 0.3 Ω/km |

## Per-unit calculations
\[
Z_{base}=\frac{V_{base}^2}{S_{base}}=4\ \Omega
\]
\[
I_{base}=\frac{S_{base}}{\sqrt{3}V_{base}}=2.887\ kA
\]

Line 1–2:
- \(Z_{12}=2+j1.5\ \Omega\)
- \(Z_{12,pu}=0.5+j0.375\)

Line 2–3:
- \(Z_{23}=1.2+j0.9\ \Omega\)
- \(Z_{23,pu}=0.3+j0.225\)

## Y-bus matrix
In siemens:
```text
[ 0.320000-j0.240000   -0.320000+j0.240000    0                 ]
[-0.320000+j0.240000    0.853333-j0.640000   -0.533333+j0.400000]
[ 0                    -0.533333+j0.400000   0.533333-j0.400000]
```

In per unit:
```text
[ 1.280000-j0.960000   -1.280000+j0.960000    0                 ]
[-1.280000+j0.960000    3.413333-j2.560000   -2.133333+j1.600000]
[ 0                    -2.133333+j1.600000   2.133333-j1.600000]
```

## Methodology
1. Create three 20 kV buses.
2. Set Bus 1 as the external grid/slack bus.
3. Add the 5 km and 3 km line sections.
4. Add constant-PQ loads at Buses 2 and 3.
5. Run AC load flow in pandapower.
6. Construct and verify Y-bus in MATLAB.
7. Export and inspect bus and line results.

## Results
Add the actual pandapower CSV outputs and voltage-profile figure here. The source report available during documentation preparation did not contain completed numerical result tables, so no bus voltage or loss values are asserted in this README.

## Assumptions and limitations
- Balanced three-phase steady-state operation.
- Line shunt capacitance and conductance neglected.
- Simplified line model.
- No physical field measurements.

