# Day 1 – Power Systems Software Setup and Introductory Two-Bus Load Flow

## Overview
Day 1 establishes the software environment and project workflow for practical power-system studies. An introductory two-bus steady-state network is modelled using Python and pandapower.

## Objectives
- Prepare Python, pandapower and MATLAB/Simulink.
- Organize a reproducible project workspace.
- Model a reference bus, branch and load bus.
- Execute an introductory AC load-flow calculation.
- Inspect solver convergence and network results.

## Tools
- Python
- pandapower
- MATLAB / Simulink
- VS Code or another Python IDE

## Network
A two-bus model consisting of a slack/reference bus, one branch and one PQ load bus.

> **Reproducibility note:** Use the exact voltage level, line parameters, load and base values from the Day 1 Python script. These numerical inputs were not available in the source material used to prepare this README, so they are intentionally not guessed here.

## Run
From the Day 1 project directory:
```bash
python code/two_bus_load_flow.py
```
Adjust the script filename to match the file in your repository.

## Expected evidence
- Source Python script.
- Solver convergence status.
- Bus voltage magnitude and angle.
- Branch power flow and losses.
- Screenshot or exported result table.

## Engineering checks
- Confirm that the power-flow solver converged.
- Check the voltage profile against the specified operating assumptions.
- Verify source power against load demand plus network losses, accounting for sign conventions.

## Limitations
This is a simplified balanced steady-state model. It is not a field measurement and does not represent transient or protection behaviour.

