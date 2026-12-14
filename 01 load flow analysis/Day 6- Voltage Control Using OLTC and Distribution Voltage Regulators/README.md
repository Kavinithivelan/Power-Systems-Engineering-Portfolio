# Day 6 — Voltage Control Using OLTC and Distribution Voltage Regulators

## 1. Objectives
Study how an on-load tap-changing (OLTC) transformer controls the receiving-side voltage of a distribution feeder. Sweep transformer tap positions and examine bus voltages and equipment loading.

By completing this exercise, you should be able to:
- Explain the purpose and operating principle of an OLTC.
- Distinguish an OLTC from an off-circuit tap changer and a distribution voltage regulator.
- Run a tap-position sensitivity study in pandapower.
- Identify the tap position that brings the far-end bus voltage closest to 1.0 pu.
- Explain why transformer tap adjustment alone may not eliminate feeder voltage drop.

## 2. Network data

The practical model extends the previous three-bus, 20 kV radial feeder by adding a 110/20 kV transformer with an OLTC.

| Parameter | Value |
|---|---:|
| Upstream source voltage | 110 kV |
| Distribution nominal voltage | 20 kV |
| Frequency | 50 Hz |
| Transformer rating | 10 MVA |
| Transformer HV/LV rating | 110/20 kV |
| Short-circuit voltage, vk | 10% |
| Resistive short-circuit component, vkr | 0.5% |
| Iron loss, pfe | 15 kW |
| No-load current, i0 | 0.1% |
| Tap side | HV |
| Tap range | -8 to +8 |
| Tap step | 1.25% |
| Neutral tap position | 0 |
| Bus 2 load | 1 MW + j0.3 MVAr |
| Bus 3 load | 2 MW + j0.5 MVAr |
| Line 1–2 length | 5 km |
| Line 2–3 length | 3 km |
| Line resistance | 0.4 Ω/km |
| Line reactance | 0.3 Ω/km |
| Modelled line maximum current | 0.4 kA |

**Important:** Transformer parameters are illustrative study values, not manufacturer-specific data. A real engineering study must use nameplate and test-report data.

## 3. OLTC operating principle

An OLTC changes the effective transformer turns ratio while the transformer remains energized and supplies its load. It allows the controlled voltage to be adjusted without interrupting supply.

Typical components:
1. **Tap selector:** selects the next tap.
2. **Diverter switch:** transfers load current from the present tap to the new tap.
3. **Transition impedance:** limits circulating current while adjacent taps are momentarily bridged.
4. **Drive mechanism and controller:** operate the mechanism when voltage error exceeds the control deadband for the configured time delay.

An off-circuit tap changer (OCTC) is operated only when the transformer is de-energized and isolated under the applicable procedure.

### Automatic voltage-control sequence
1. Measure the controlled voltage.
2. Compare it with the reference.
3. Check whether the error is outside the deadband.
4. Apply the time delay.
5. Issue a tap-up or tap-down command.
6. Re-measure voltage and repeat only if required.

Deadband and time delay reduce unnecessary tap operations and hunting. Tap direction depends on the tap winding location and manufacturer/model convention. Determine the direction from this simulation's actual results rather than assuming positive tap position always raises LV voltage.

## 4. Key equations

### Approximate feeder voltage drop
For a balanced three-phase short feeder, a commonly used approximation is:

\[
\Delta V_{LL}\approx \sqrt{3}I(R\cos\phi+X\sin\phi)
\]

This form assumes lagging power factor and uses the appropriate per-phase series resistance and reactance.

### Tap-ratio approximation
For a convention where positive steps represent a boost:

\[
V_{secondary}=V_{secondary,0}\left(1+\frac{ns}{100}\right)
\]

where:
- \(n\) = number of tap steps,
- \(s\) = percentage voltage change per step,
- \(V_{secondary,0}\) = secondary voltage at neutral tap.

For this study, the tap step magnitude is 1.25%. Check the model's tap side and sign convention before interpreting the direction.

### Per-unit voltage
\[
V_{pu}=\frac{V_{actual}}{V_{base}}
\]

At a 20 kV nominal bus, 1.0 pu corresponds to 20 kV line-to-line.

## 5. Practical implementation

Save the supplied script as:

```text
code/day6_oltc_tap_study.py
```

Run it from the project root:

```bash
python code/day6_oltc_tap_study.py
```

The script is designed to:
- Build the 110/20 kV transformer and three-bus radial feeder.
- Sweep tap positions from -8 through +8.
- Run AC Newton–Raphson power flow for each tap position.
- Record bus voltage magnitudes and equipment loading.
- Identify the tested tap position for which Bus 3 is closest to 1.0 pu.
- Export a CSV and a voltage-profile plot.

## 6. Expected output files

After a successful run, check for:

```text
results/
    day6_oltc_tap_results.csv

figures/
    day6_oltc_voltage_profile.png
```

The exact filenames depend on the script version. Keep the script and output filenames consistent.

## 8. Engineering interpretation

Use your actual results to answer:
1. Does Bus 3 voltage rise or fall as tap position increases in this model?
2. Which tap position gives Bus 3 voltage closest to 1.0 pu?
3. Does improving transformer secondary voltage bring every downstream bus to 1.0 pu?
4. Why can the far-end bus remain below target under heavy loading?
5. How do transformer and line loading change with tap position?
6. Would a distribution voltage regulator or local reactive-power compensation help?

A tap change adjusts the feeder's sending-end voltage. It does not remove the voltage drop caused by current flowing through feeder impedance. Therefore, the far-end voltage may remain low under heavy load even after the transformer tap is adjusted.

## 9. Comparison of voltage-control methods

| Method | Main function | Typical application |
|---|---|---|
| OLTC | Adjusts transformer ratio under load | Substation transformer voltage control |
| Distribution voltage regulator | Adjusts voltage along a feeder | Long distribution feeders |
| Shunt capacitor bank | Supplies reactive power locally | Power-factor and voltage support |
| Shunt reactor | Absorbs reactive power | Lightly loaded or cable-heavy networks |
| SVC | Dynamic reactive-power compensation | Transmission and industrial networks |
| STATCOM | Fast dynamic reactive-current support | Weak grids and renewable integration |

Coordination is important: an OLTC and downstream regulator should not continuously counteract each other. Practical schemes use suitable voltage references, deadbands, time delays and operating priorities.

## 10. Validation checklist
- [ ] Script runs without Python errors.
- [ ] Each tested tap position has a recorded power-flow result.
- [ ] Power flow converges for each valid case.
- [ ] Tap positions remain within configured limits.
- [ ] CSV contains bus voltages and loading values.
- [ ] Plot is generated and labelled with units.
- [ ] Selected tap is verified directly from the CSV.
- [ ] Tap direction is interpreted from actual model output.
- [ ] No result is fabricated or inferred without evidence.

## 13. Learning outcome

After completing the simulation and interpretation, you should be able to explain how an OLTC regulates transformer secondary voltage, how tap position affects the downstream feeder voltage profile, and why feeder impedance and reactive demand continue to influence far-end voltage.