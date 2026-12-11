# Three-Bus Power System Network Modelling and Load-Flow Analysis

**Domain:** Electrical Engineering -- Power Systems\
**Project type:** Simulation and analytical verification\
**Tools:** Python, pandapower, MATLAB

## 1. Project overview

This project models a balanced 20 kV, three-bus radial feeder. Bus 1 is
the slack/reference bus, while Buses 2 and 3 are PQ load buses. Python
and pandapower are used for steady-state AC load-flow analysis. MATLAB
is used to independently construct and verify the bus-admittance matrix
(Y-bus).

The study demonstrates a complete introductory power-system analysis
workflow: network representation, line-impedance calculation, per-unit
conversion, Y-bus construction, load-flow simulation, result extraction
and engineering interpretation.

## 2. Network data

  Parameter                                   Value
  ------------------------------ ------------------
  Nominal line-to-line voltage                20 kV
  Base apparent power                       100 MVA
  Frequency                                   50 Hz
  Bus 1                                   Slack bus
  Bus 2 load                       1 MW + j0.3 MVAr
  Bus 3 load                       2 MW + j0.5 MVAr
  Line 1--2 length                             5 km
  Line 2--3 length                             3 km
  Line resistance                          0.4 Ω/km
  Line reactance                           0.3 Ω/km

## 3. Key calculations

Base impedance:

`Z_base = V_base² / S_base = 20² / 100 = 4 Ω`

Base current:

`I_base = S_base / (√3 × V_base) = 2.887 kA`

  Branch   Impedance (Ω)   Impedance (p.u.)
  -------- --------------- ------------------
  1--2     2 + j1.5        0.5 + j0.375
  2--3     1.2 + j0.9      0.3 + j0.225

## 4. Simulation results

Values below are transcribed from the simulation result tables in the
project report.

### Bus voltages

  Bus       Voltage (p.u.)   Angle (degrees)
  ------- ---------------- -----------------
  Bus 1           1.000000          0.000000
  Bus 2           0.981527         -0.423216
  Bus 3           0.974209         -0.602975

### Line results

  -----------------------------------------------------------------------
  Line           Active loss  Reactive loss   Current (kA)    Loading (%)
                        (MW)         (MVAr)                
  ----------- -------------- -------------- -------------- --------------
  1--2              0.050535       0.037901       0.091774        22.9435

  2--3              0.013434       0.010076       0.061087        15.2719

  **Total       **0.063969**   **0.047977**            ---            ---
  losses**                                                 
  -----------------------------------------------------------------------

Bus 3 has the lowest voltage because it is downstream of both line
sections. Line 1--2 has the higher current because it supplies both
downstream loads. The external-grid supply magnitude is approximately
3.063969 MW and 0.847977 MVAr for a total specified load of 3 MW and 0.8
MVAr.

## 5. Y-bus verification

The Y-bus matrix was constructed from the two branch admittances and
independently checked in MATLAB. The per-unit matrix is obtained by
multiplying the siemens matrix by the 4 Ω base impedance.

This MATLAB task verifies network admittance modelling; it should not be
described as an independent MATLAB load-flow solution unless a separate
load-flow solver has also been implemented.

## 6. How to reproduce

1.  Install Python 3.
2.  Install pandapower: `python -m pip install pandapower`.
3.  Open a terminal in the project folder.
4.  Run the Python model: `python code/three_bus_load_flow.py`.
5.  Confirm that the script completes without a convergence error.
6.  Check the generated bus, line and external-grid result files.
7.  Open `ybus_verification.m` in MATLAB and run it from the project
    directory.
8.  Compare the MATLAB Y-bus values against the analytical matrix
    included in the report.

If the script uses relative output paths, ensure the `results/` and
`figures/` folders exist and run it from the expected project directory.
Record your Python, pandapower and MATLAB versions when publishing a
reproducible release.

## 7. Model assumptions and limitations

-   Balanced three-phase, steady-state operation.
-   Series-impedance line model; shunt capacitance and conductance
    neglected.
-   Constant-PQ loads.
-   No transformer, distributed generation, capacitor bank, voltage
    regulator or protection equipment.
-   No physical prototype or field measurements.

## 8. Skills demonstrated

-   Power-system single-line network modelling.
-   Three-phase per-unit calculations.
-   Transmission-line impedance calculation.
-   Bus-admittance matrix construction.
-   AC load-flow simulation using pandapower.
-   MATLAB-based numerical verification.
-   Voltage-profile, line-loading and loss interpretation.
-   Technical reporting and reproducible project documentation.

## 9. Next planned extensions

These are proposed next steps, not completed features:

1.  Load variation and power-factor sensitivity.
2.  Voltage improvement using shunt capacitor compensation.
3.  Distributed-generation connection and voltage impact.
4.  Short-circuit analysis.
5.  Protection coordination study.

## References

-   [pandapower documentation](https://pandapower.readthedocs.io/)
-   [MATLAB documentation](https://www.mathworks.com/help/matlab/)
-   Python documentation: https://docs.python.org/3/

------------------------------------------------------------------------

**Portfolio note:** This is a student simulation project. Results are
software-model outputs, not measured field data.
