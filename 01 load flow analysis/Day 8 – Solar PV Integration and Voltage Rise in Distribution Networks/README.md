# Day 8 – Solar PV Integration and Voltage Rise in Distribution Networks

## Objective
Study how increasing distributed solar PV generation affects:
- Distribution-bus voltage profiles
- Grid import and export
- Feeder and transformer loading
- Line, transformer, and total active-power losses

The study uses a steady-state AC load-flow model and increases PV generation at Bus 3 from 0 MW to 5 MW.

## System Model
The simulation continues the three-bus distribution network used in the previous studies.

| Parameter | Model description |
|---|---|
| Upstream network | External grid connected at the HV side |
| Transformer | 110/20 kV, 10 MVA |
| Transformer tap | Fixed at -2 for this study |
| Distribution network | Two-line, three-bus feeder |
| PV connection | Bus 3 |
| PV model | Static generator (`sgen`) at unity power factor |
| PV reactive power | 0 MVAr |
| PV output sweep | 0 to 5 MW in 0.5 MW steps |
| Load | Kept unchanged during the PV sweep |
| Load-flow method | AC Newton–Raphson |
| Voltage assessment band | 0.95–1.05 pu |

**Important:** This is a steady-state, unity-power-factor PV study. It does not simulate irradiance variation, dynamic inverter control, Volt-VAR, Volt-Watt, battery storage, or protection behaviour.

## Theory

### 1. PV penetration
PV penetration is calculated relative to the fixed feeder active load:

\[
\text{PV penetration (\%)} =
\frac{P_{\mathrm{PV}}}{P_{\mathrm{Load}}}\times 100
\]

For this study, the fixed active load is 3 MW. Therefore, 3 MW PV corresponds to 100% penetration.

### 2. Voltage rise
Distributed generation changes the direction and magnitude of feeder power flow. As local PV generation increases, upstream import decreases. At sufficiently high generation, the feeder exports power and downstream voltage can rise.

A simplified voltage-change relationship for a radial feeder is:

\[
\Delta V \approx \frac{RP+XQ}{V}
\]

The exact sign and value depend on the adopted power-flow direction and sign convention. The simulation uses an AC load-flow solution rather than this approximation.

### 3. Reverse power flow
The CSV reports grid active power using this sign convention:
- Positive value: import from the grid.
- Negative value: export to the grid.

## Simulation Results

### PV output and voltage profile

| PV output (MW) | PV penetration (%) | Bus 1 (pu) | Bus 2 (pu) | Bus 3 (pu) |
|---:|---:|---:|---:|---:|
| 0.0 | 0.00 | 1.015372 | 0.997193 | 0.989992 |
| 0.5 | 16.67 | 1.015914 | 1.000346 | 0.994689 |
| 1.0 | 33.33 | 1.016394 | 1.003403 | 0.999275 |
| 1.5 | 50.00 | 1.016815 | 1.006368 | 1.003753 |
| 2.0 | 66.67 | 1.017177 | 1.009245 | 1.008128 |
| 2.5 | 83.33 | 1.017483 | 1.012035 | 1.012402 |
| 3.0 | 100.00 | 1.017733 | 1.014741 | 1.016579 |
| 3.5 | 116.67 | 1.017930 | 1.017367 | 1.020663 |
| 4.0 | 133.33 | 1.018075 | 1.019914 | 1.024655 |
| 4.5 | 150.00 | 1.018168 | 1.022385 | 1.028560 |
| 5.0 | 166.67 | 1.018211 | 1.024782 | 1.032379 |

### Grid import/export and total losses

| PV output (MW) | Grid active power (MW) | Operating condition | Total losses (MW) |
|---:|---:|---|---:|
| 0.0 | 3.082489 | Import | 0.082489 |
| 0.5 | 2.561355 | Import | 0.061355 |
| 1.0 | 2.044860 | Import | 0.044860 |
| 1.5 | 1.532871 | Import | 0.032871 |
| 2.0 | 1.025263 | Import | 0.025263 |
| 2.5 | 0.521918 | Import | 0.021918 |
| 3.0 | 0.022728 | Import | 0.022728 |
| 3.5 | -0.472406 | Export | 0.027594 |
| 4.0 | -0.963580 | Export | 0.036420 |
| 4.5 | -1.450881 | Export | 0.049119 |
| 5.0 | -1.934390 | Export | 0.065610 |

### Loss components

At the minimum-total-loss operating point (2.5 MW PV):
- Line losses = 0.005824 MW
- Transformer losses = 0.016094 MW
- Total losses = 0.021918 MW

At 0 MW PV:
- Line losses = 0.061953 MW
- Transformer losses = 0.020536 MW
- Total losses = 0.082489 MW

The reduction in total losses from the 0 MW case to the 2.5 MW case is approximately 73.43%.

## Engineering Observations

1. **Voltage rises as PV output increases.** Bus 3 voltage rises from 0.989992 pu at 0 MW PV to 1.032379 pu at 5 MW PV.
2. **Grid import decreases.** At 3 MW PV, grid import is only 0.022728 MW.
3. **Reverse power flow begins between 3.0 MW and 3.5 MW PV.** The grid active-power result changes from +0.022728 MW to -0.472406 MW.
4. **Losses have a minimum rather than decreasing continuously.** The lowest recorded total loss is 0.021918 MW at 2.5 MW PV. At higher PV output, reverse power flow increases feeder losses.
5. **No voltage-limit violation is indicated by the three bus-voltage columns.** Their values remain between 0.95 pu and 1.05 pu throughout the tested PV range.

## Data-Quality Note
The CSV's `minimum_voltage_pu` field reports exactly 1.000000 pu for every case from 1.5 MW PV onward. This does not agree with the minimum of the three displayed bus voltages. For example, at 1.5 MW PV, the lowest displayed bus voltage is Bus 3 at 1.003753 pu, not 1.000000 pu.

The bus-voltage values and the `maximum_voltage_pu` values are retained as exported. The `minimum_voltage_pu` column should be checked in the Python script before using it for automated voltage-limit assessment. This inconsistency does not change the voltage values shown in the bus-specific columns.

## Conclusion
The study demonstrates that increasing distributed PV generation can improve downstream voltage and reduce network losses up to an operating point. Beyond the minimum-loss point, further PV generation causes reverse power flow and increases losses. In this model, reverse power flow appears between 3.0 MW and 3.5 MW PV, while all three reported bus voltages remain within the selected 0.95–1.05 pu band.

The results support the need to assess voltage regulation, inverter reactive-power capability, export limits, and feeder loading when integrating high levels of distributed solar PV.