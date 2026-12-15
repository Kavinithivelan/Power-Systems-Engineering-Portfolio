# Day 7 – Automatic Voltage Regulation and Coordinated Voltage Control

## Project overview
This study compares four steady-state voltage-control scenarios on a radial 20 kV distribution feeder: no compensation, OLTC only, a 0.15 MVAr capacitor bank at Bus 3, and coordinated OLTC/capacitor selection.

## Objectives
- Understand AVR feedback, voltage reference, deadband and time delay.
- Explain line-drop compensation (LDC).
- Study coordination between an OLTC and downstream reactive-power compensation.
- Compare bus voltages, equipment loading and active-power losses.
- Interpret why an optimization routine may select zero capacitor compensation.

## Network parameters

| Parameter | Value |
|---|---:|
| Grid voltage | 110 kV |
| Feeder nominal voltage | 20 kV |
| Transformer rating | 10 MVA |
| Transformer impedance | 10% |
| Transformer `vkr` | 0.5% |
| Frequency | 50 Hz |
| Line 1–2 length | 5 km |
| Line 2–3 length | 3 km |
| Line resistance | 0.4 Ω/km |
| Line reactance | 0.3 Ω/km |
| Bus 2 load | 1.0 MW + j0.3 MVAr |
| Bus 3 load | 2.0 MW + j0.5 MVAr |
| OLTC range | −8 to +8 |
| OLTC step size | 1.25% |
| Capacitor study values | 0, 0.15 and 0.30 MVAr |

The capacitor is represented as a shunt at Bus 3. In the pandapower model, capacitive injection is represented using negative `q_mvar`.

## Engineering background

### Automatic voltage regulation
The voltage error is:

\[
e = V_{ref} - V_{measured}
\]

An AVR compares measured voltage with a reference. A deadband avoids unnecessary action for small deviations, while a time delay helps prevent excessive tap operations and hunting.

### Line-drop compensation
For a balanced three-phase feeder, an approximate line-to-line voltage-drop expression is:

\[
\Delta V_{LL} \approx \sqrt{3}I(R\cos\phi + X\sin\phi)
\]

LDC estimates remote load-centre voltage using local voltage and current measurements. Incorrect settings can cause voltage errors, especially when distributed generation produces reverse power flow.

### OLTC and capacitor coordination
An OLTC changes transformer ratio and affects the downstream voltage profile. A shunt capacitor supplies reactive power locally and may reduce reactive current and feeder losses. Excessive compensation can cause overvoltage and may interact with harmonics.

### Reverse power flow
High distributed generation with low local demand can cause power to flow towards the substation. Voltage-control settings designed only for peak-load operation may be unsuitable during high-generation conditions.

## Simulation method
The study uses steady-state AC Newton–Raphson power flow.

- The OLTC-only case searches tap positions from −8 to +8.
- The coordinated case searches tap positions and capacitor values of 0, 0.15 and 0.30 MVAr.
- Voltage feasibility limits are 0.95–1.05 pu.
- The objective is to minimize the maximum absolute deviation of the three bus voltages from 1.0 pu, subject to those limits.

This is a steady-state candidate-selection study. It does not model AVR time delays, tap-operation sequences, capacitor switching transients, dynamic stability, harmonic resonance or time-varying renewable generation.

## Actual simulation results
Values reproduced from the supplied CSV:

| scenario            |   tap_position |   capacitor_mvar |   bus1_voltage_pu |   bus2_voltage_pu |   bus3_voltage_pu |   total_losses_mw |
|:--------------------|---------------:|-----------------:|------------------:|------------------:|------------------:|------------------:|
| No compensation     |              0 |         0.000000 |          0.989410 |          0.970728 |          0.963327 |          0.085445 |
| OLTC only           |             -2 |         0.000000 |          1.015372 |          0.997193 |          0.989992 |          0.082489 |
| Capacitor only      |              0 |         0.150000 |          0.990848 |          0.972743 |          0.965684 |          0.083555 |
| Coordinated control |             -2 |         0.000000 |          1.015372 |          0.997193 |          0.989992 |          0.082489 |

All four reported scenarios satisfy the study voltage limits of 0.95–1.05 pu.

## Active-power loss comparison
- **No compensation:** 0.085445 MW (baseline).
- **OLTC only:** 0.082489 MW (3.46% lower than baseline).
- **Capacitor only:** 0.083555 MW (2.21% lower than baseline).
- **Coordinated control:** 0.082489 MW (3.46% lower than baseline).

Total active-power losses are calculated as:

\[
P_{loss,total} = P_{loss,line} + P_{loss,transformer}
\]

In this recorded operating condition, OLTC-only operation produces lower total active-power losses than the capacitor-only case. The capacitor-only case also reduces losses relative to the no-compensation case.

## Equipment loading
| scenario            |   transformer_loading_percent |   line1_loading_percent |   line2_loading_percent |
|:--------------------|------------------------------:|------------------------:|------------------------:|
| No compensation     |                        32.292 |                  23.201 |                  15.444 |
| OLTC only           |                        32.240 |                  22.579 |                  15.028 |
| Capacitor only      |                        31.879 |                  22.902 |                  15.187 |
| Coordinated control |                        32.240 |                  22.579 |                  15.028 |

## Key engineering finding
The coordinated-control optimizer selected **tap position −2 and capacitor compensation 0 MVAr**. Its bus voltages and total losses are identical to the OLTC-only case.

Under the chosen objective, voltage limits and candidate capacitor sizes, the optimizer did not find a reason to select a non-zero capacitor bank. This does not prove that capacitor banks have no engineering value; another operating condition, capacitor size or location, objective function, or cost model could produce a different selection.

## Engineering interpretation
1. Voltage decreases from Bus 1 towards Bus 3 due to feeder impedance and load current.
2. OLTC adjustment changes the voltage profile at all downstream buses.
3. The 0.15 MVAr capacitor case slightly improves the recorded bus voltages compared with no compensation.
4. OLTC-only operation has the lowest recorded total active-power losses among the non-baseline cases.
5. The coordinated result matches OLTC-only because the optimizer selected zero capacitor compensation.
6. Compliance at one operating point does not guarantee compliance during peak load or high solar generation.

Run from the project root:

```bash
python code/day7_coordinated_voltage_control.py
```

## Limitations and recommended extensions
- Study peak-load and low-load conditions.
- Add distributed generation and investigate reverse power flow.
- Test additional capacitor sizes and locations.
- Include switching cost or OLTC operation count in the optimization objective.
- Implement explicit AVR deadband and time-delay logic.
- Evaluate voltage compliance across multiple operating conditions.
- Assess harmonic resonance and switching transients before specifying real capacitor equipment.

## Validation checklist
- [x] Four operating scenarios are present in the supplied CSV.
- [x] Bus voltages are within the selected 0.95–1.05 pu limits.
- [x] Line and transformer losses are included in total losses.
- [x] Coordinated-control output is compared with OLTC-only operation.
- [ ] Archive and inspect the generated voltage-comparison graph.
- [ ] Archive and inspect the generated loss-comparison graph.
- [ ] Validate high-load and reverse-power-flow operating cases.
- [ ] Complete the Day 7 engineering assessment.

## Conclusion
This Day 7 study compares steady-state voltage profiles and active-power losses for OLTC and shunt-capacitor scenarios. In the supplied results, OLTC-only operation gives the lowest total losses, while the coordinated optimizer selects the same operating point with zero capacitor compensation. Further multi-condition and control-dynamics studies are required before making a utility equipment recommendation.
