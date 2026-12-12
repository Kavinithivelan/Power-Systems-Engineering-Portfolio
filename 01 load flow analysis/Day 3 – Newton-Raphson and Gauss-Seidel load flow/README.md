# Day 3 – AC Load Flow: Newton–Raphson vs Gauss–Seidel

## Overview
This project compares two iterative AC load-flow algorithms on the three-bus radial feeder developed on Day 2:
- Newton–Raphson (NR)
- Gauss–Seidel (GS)

The study compares convergence, bus voltage magnitudes and angles, line flows and losses.

## Network
Use the same Day 2 network without changing its parameters:
- Base: 100 MVA, 20 kV, 50 Hz
- Bus 1: slack, 1.0 p.u., 0°
- Bus 2 load: 1 MW + j0.3 MVAr
- Bus 3 load: 2 MW + j0.5 MVAr
- Line 1–2: 5 km, 0.4 Ω/km, 0.3 Ω/km
- Line 2–3: 3 km, 0.4 Ω/km, 0.3 Ω/km

## Theory
The AC power-flow equations are derived from:
\[
I_{bus}=Y_{bus}V_{bus},\qquad S_i=V_i I_i^*
\]

Gauss–Seidel updates bus voltages sequentially using the latest available values. Newton–Raphson forms the active/reactive power mismatch vector and solves a Jacobian correction system for voltage-angle and voltage-magnitude updates.

## Software
- Python
- pandapower
- MATLAB (equation/Y-bus verification)

## Run
From the Day 3 project root:
```bash
python code/load_flow_comparison.py
python code/plot_comparison.py
```
Ensure the output directories exist or are created by the scripts.

## Outputs to commit
- NR and GS convergence status.
- Bus result CSV files.
- Line result CSV files.
- Source/external-grid result CSV files.
- `method_comparison.csv`.
- Voltage comparison plot.
- Engineering report with actual results.

## Results and validation
Populate this section with the actual outputs from your run. Record solver algorithm, initialisation, tolerance, iteration limit, convergence status, bus voltage magnitudes/angles and line losses/loading. Compare NR and GS only when both have converged.

Do not copy expected or Day 2 values into the Day 3 results table as if they were newly calculated. The actual Day 3 output files were not present in the source material used to prepare this README.

## Engineering checks
- Confirm both methods use identical network data.
- Check convergence status and solver settings.
- Calculate the maximum absolute difference between NR and GS bus voltage magnitudes.
- Check active and reactive power balance, respecting software sign conventions.
- Investigate discrepancies before concluding that the methods agree.

## Limitations
Balanced, steady-state, simplified three-bus model. No field measurements, transient stability, unbalanced load flow or protection study.

