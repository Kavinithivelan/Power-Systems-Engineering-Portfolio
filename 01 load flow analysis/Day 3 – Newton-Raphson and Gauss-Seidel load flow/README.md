# Day 3 — Load Flow: Gauss–Seidel and Newton–Raphson

## Objective
Apply iterative load-flow methods to the three-bus radial network from Day 2. Compare Gauss–Seidel (GS) and Newton–Raphson (NR) using convergence, bus voltages, angles and system losses.

## Network carried forward
| Parameter | Value |
|---|---:|
| Base power | 100 MVA |
| Nominal voltage | 20 kV |
| Frequency | 50 Hz |
| Topology | Bus 1–Bus 2–Bus 3 |
| Slack bus | Bus 1 |
| Bus 2 load | 1 MW + j0.3 MVAr |
| Bus 3 load | 2 MW + j0.5 MVAr |
| Line 1–2 | 5 km; 0.4 + j0.3 Ω/km |
| Line 2–3 | 3 km; 0.4 + j0.3 Ω/km |
| Shunt capacitance | Neglected |

## Engineering purpose
Load-flow analysis determines steady-state bus-voltage magnitudes and angles, generator outputs, line power flows and network losses. It is used in network planning, voltage assessment, new-load connection studies and renewable-grid integration.

## Bus classifications
- **Slack bus:** specified voltage magnitude and angle; balances system power mismatch.
- **PV bus:** specified active power and voltage magnitude; reactive power and angle are solved, subject to limits.
- **PQ bus:** specified active and reactive power; voltage magnitude and angle are solved.

For this training model, Bus 1 is slack and Buses 2 and 3 are PQ load buses.

## Gauss–Seidel method
For a PQ bus i:
\[
V_i^{(k+1)}=\frac{1}{Y_{ii}}\left[
\frac{P_i-jQ_i}{(V_i^{(k)})^*}
-\sum_{j\ne i}Y_{ij}V_j
\right]
\]
Use the latest available voltage estimates within an iteration. Ensure the sign convention for load power and bus injection is consistent.

**Characteristics:** simple implementation, low memory requirement and sequential voltage updates; however, convergence can be slow and is sensitive to system characteristics and initial conditions.

## Newton–Raphson method
The linearised correction equation is:
\[
\begin{bmatrix}\Delta P\\\Delta Q\end{bmatrix}
=
\begin{bmatrix}J_1&J_2\\J_3&J_4\end{bmatrix}
\begin{bmatrix}\Delta\theta\\\Delta|V|\end{bmatrix}
\]
The Jacobian relates active/reactive power mismatches to voltage-angle and magnitude corrections.

Procedure:
1. Initialise voltage magnitudes and angles.
2. Calculate bus active and reactive powers.
3. Form the mismatch vector.
4. Check the maximum mismatch against tolerance.
5. Form and solve the Jacobian correction equations.
6. Update state variables and repeat until convergence.

**Characteristics:** more computation per iteration, but generally faster convergence near a well-behaved solution and commonly preferred for larger networks.

## Fast Decoupled Load Flow
Fast Decoupled Load Flow approximates the active-power/angle and reactive-power/voltage-magnitude relationships as decoupled. This can reduce computational effort in suitable transmission networks. The approximation is less reliable where its assumptions are weak, such as some high R/X networks.

## Method comparison
| Criterion | Gauss–Seidel | Newton–Raphson |
|---|---|---|
| Update | Sequential voltage updates | Jacobian-based state correction |
| Work per iteration | Usually lower | Usually higher |
| Convergence | Often slower | Often faster |
| Memory | Relatively low | Higher |
| Large-system use | Less attractive in many cases | Generally preferred |

## Implementation
Use the same network data and bus classifications for both methods. Run the actual Day 3 script, for example:
```bash
python code/day3_load_flow_comparison.py
```

## Validation and troubleshooting
- Confirm identical network data, bus types and per-unit bases.
- Check load/injection sign convention.
- Confirm slack voltage remains fixed.
- Check Y-bus dimensions and bus ordering.
- Verify mismatch tolerance and iteration limit.
- If convergence fails, inspect initial estimates, input data, mismatch history and update equations.
- Compare final power balance and voltages, not iteration count alone.
- NR mismatch need not decrease monotonically at every iteration.

## Engineering interpretation
1. Do both methods converge to approximately the same operating point?
2. Which method required fewer iterations in this particular case?
3. How does voltage magnitude change from Bus 1 to Bus 3?
4. What do line flows and losses indicate?
5. Are the voltages and line loading acceptable against the limits assumed for the study?
6. What could explain a difference between the methods?