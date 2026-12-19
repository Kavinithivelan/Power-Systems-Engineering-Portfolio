# Day 9 – Solar PV Inverter Control

## Objective
To study how grid-connected PV inverter control affects distribution-network voltage, reactive power, active-power export, and system losses under high solar generation.

## Network Model
The Day 9 study uses the same three-bus network developed in Day 8.

- System frequency: 50 Hz
- Grid voltage: 110 kV
- Distribution voltage: 20 kV
- Transformer: 110/20 kV, 10 MVA
- Transformer tap position: -2
- Line 1–2: 5 km
- Line 2–3: 3 km
- Line resistance: 0.4 ohm/km
- Line reactance: 0.3 ohm/km
- Bus 2 load: 1 MW + j0.3 MVAr
- Bus 3 load: 2 MW + j0.5 MVAr
- PV connection: Bus 3
- Available PV active power: 5 MW
- Illustrative inverter rating: 5.5 MVA

The AC load flow is solved using the Newton–Raphson method in pandapower.

## Control Cases
Four operating cases were compared:

1. **Unity power factor:** PV inverter reactive power is set to zero.
2. **Fixed reactive-power absorption:** The inverter absorbs 0.5 MVAr.
3. **Volt-VAR:** Reactive power is adjusted iteratively according to the measured Bus 3 voltage. The inverter reactive-power capability is limited by its 5.5 MVA rating.
4. **Volt-Watt:** Active power is reduced when Bus 3 voltage exceeds 1.05 pu, reaching zero at 1.10 pu.

## Simulation Results

The following values are taken from the uploaded `day9_inverter_control_comparison.csv` file.

| Scenario | PV output (MW) | PV Q (MVAr) | Bus 1 (pu) | Bus 2 (pu) | Bus 3 (pu) | Grid P (MW) | Total losses (MW) | Curtailment (MW) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A - Unity PF | 5.000 | 0.0000 | 1.01821 | 1.02478 | 1.03238 | -1.93439 | 0.06561 | 0.000 |
| B - Fixed Q absorption | 5.000 | -0.5000 | 1.01318 | 1.01790 | 1.02445 | -1.92594 | 0.07406 | 0.000 |
| C - Volt-VAR | 5.000 | -0.2947 | 1.01525 | 1.02074 | 1.02772 | -1.92993 | 0.07007 | 0.000 |
| D - Volt-Watt | 5.000 | 0.0000 | 1.01821 | 1.02478 | 1.03238 | -1.93439 | 0.06561 | 0.000 |

**Sign convention:** Positive PV Q represents reactive-power injection; negative PV Q represents reactive-power absorption. Positive grid active power represents import; negative grid active power represents export.

## Observations
- All four cases remained within the study voltage band of 0.95–1.05 pu.
- Under unity power factor, Bus 3 voltage was 1.032379 pu and the grid exported 1.934390 MW.
- Fixed absorption of 0.5 MVAr reduced Bus 3 voltage to 1.024445 pu. In this simulation, total losses increased from 0.065610 MW to 0.074057 MW.
- The Volt-VAR controller converged in 6 outer iterations and settled at -0.294749 MVAr. Bus 3 voltage was 1.027719 pu.
- Volt-Watt did not curtail PV output because the measured voltage remained below its 1.05 pu activation threshold. Therefore, its result matched the unity-power-factor case.
- No PV active-power curtailment occurred in any of the four simulated cases.

## Engineering Interpretation
Reactive-power absorption reduced the voltage at the PV connection bus in this feeder. However, it also increased current and network losses in the tested operating point. Voltage improvement should therefore be assessed together with losses, equipment loading, and inverter capability.

Volt-Watt remained inactive because the Bus 3 voltage did not reach the selected threshold. This does not demonstrate that Volt-Watt is ineffective; it shows that the selected operating point did not activate the control curve.

## Limitations
- This is a steady-state AC load-flow comparison, not a dynamic inverter-control or electromagnetic-transient simulation.
- The Volt-VAR and Volt-Watt curves are illustrative settings for this exercise, not universal grid-code settings.
- Only one high-PV operating point (5 MW available PV) was compared.
- The inverter rating and fixed reactive-power command are modelling assumptions.
- The results do not include time-varying solar irradiance, load variation, protection coordination, or detailed inverter dynamics.

## Validation Status
- [x] Four scenario results exported to CSV
- [x] Newton–Raphson load flow completed for the reported cases
- [x] Volt-VAR outer iteration converged (6 iterations)
- [x] Bus voltage limits checked against 0.95–1.05 pu

## Conclusion
The study demonstrates that smart-inverter reactive-power control can reduce voltage rise during high PV generation, but voltage improvement does not necessarily reduce network losses. Volt-Watt curtailment was not activated at the tested operating point because the PV-bus voltage remained below 1.05 pu.
