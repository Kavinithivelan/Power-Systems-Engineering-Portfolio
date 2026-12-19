"""
DAY 9 - SOLAR PV SMART INVERTER CONTROL
Based on the user's Day 8 pandapower network model.

Scenarios at 5 MW available PV:
A. Unity power factor (Q = 0)
B. Fixed reactive-power absorption (Q < 0)
C. Volt-VAR control (voltage-dependent Q)
D. Volt-Watt control (voltage-dependent active-power curtailment)

Sign convention used by pandapower sgen:
    p_mw > 0 : active-power injection
    q_mvar > 0 : reactive-power injection
    q_mvar < 0 : reactive-power absorption

This is a steady-state AC load-flow study, not a dynamic inverter-control model.
"""

import os
import math
import pandas as pd
import pandapower as pp
import matplotlib.pyplot as plt

os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)

# ---------------------------------------------------------------------
# 1. NETWORK MODEL - retained from Day 8
# ---------------------------------------------------------------------

PV_AVAILABLE_MW = 5.0
INVERTER_RATING_MVA = 5.5
TAP_POSITION = -2
VOLTAGE_MIN_PU = 0.95
VOLTAGE_MAX_PU = 1.05


def build_network(pv_mw=PV_AVAILABLE_MW, pv_q_mvar=0.0,
                  tap_position=TAP_POSITION):
    net = pp.create_empty_network(f_hz=50)

    hv = pp.create_bus(net, vn_kv=110, name="Grid 110 kV")
    b1 = pp.create_bus(net, vn_kv=20, name="Bus 1")
    b2 = pp.create_bus(net, vn_kv=20, name="Bus 2")
    b3 = pp.create_bus(net, vn_kv=20, name="Bus 3")

    pp.create_ext_grid(net, bus=hv, vm_pu=1.0, name="Grid")

    pp.create_transformer_from_parameters(
        net,
        hv_bus=hv,
        lv_bus=b1,
        sn_mva=10,
        vn_hv_kv=110,
        vn_lv_kv=20,
        vk_percent=10.0,
        vkr_percent=0.5,
        pfe_kw=15,
        i0_percent=0.1,
        shift_degree=0,
        tap_side="hv",
        tap_neutral=0,
        tap_min=-8,
        tap_max=8,
        tap_step_percent=1.25,
        tap_pos=tap_position,
        tap_changer_type="Ratio",
        name="110/20 kV OLTC"
    )

    pp.create_line_from_parameters(
        net, b1, b2,
        length_km=5,
        r_ohm_per_km=0.4,
        x_ohm_per_km=0.3,
        c_nf_per_km=0,
        max_i_ka=0.4,
        name="Line 1-2"
    )

    pp.create_line_from_parameters(
        net, b2, b3,
        length_km=3,
        r_ohm_per_km=0.4,
        x_ohm_per_km=0.3,
        c_nf_per_km=0,
        max_i_ka=0.4,
        name="Line 2-3"
    )

    pp.create_load(net, b2, p_mw=1.0, q_mvar=0.3, name="Load 2")
    pp.create_load(net, b3, p_mw=2.0, q_mvar=0.5, name="Load 3")

    # Create the PV static generator in every case, including zero output,
    # so its table index is predictable.
    pp.create_sgen(
        net,
        bus=b3,
        p_mw=pv_mw,
        q_mvar=pv_q_mvar,
        name="Solar PV inverter"
    )

    return net, b1, b2, b3


# ---------------------------------------------------------------------
# 2. INVERTER CAPABILITY AND CONTROL FUNCTIONS
# ---------------------------------------------------------------------

def inverter_q_limit(p_mw, sn_mva=INVERTER_RATING_MVA):
    """Available reactive-power magnitude at the present active power."""
    return math.sqrt(max(sn_mva**2 - p_mw**2, 0.0))


def volt_var_control(voltage_pu, p_mw,
                     sn_mva=INVERTER_RATING_MVA):
    """
    Simplified Volt-VAR curve.
    Positive Q = injection; negative Q = absorption in pandapower sgen.
    """
    q_max = inverter_q_limit(p_mw, sn_mva)

    if voltage_pu <= 0.92:
        q_command = q_max
    elif voltage_pu < 0.98:
        q_command = q_max * (0.98 - voltage_pu) / 0.06
    elif voltage_pu <= 1.02:
        q_command = 0.0
    elif voltage_pu < 1.08:
        q_command = -q_max * (voltage_pu - 1.02) / 0.06
    else:
        q_command = -q_max

    return max(-q_max, min(q_command, q_max))


def volt_watt_control(voltage_pu, p_available_mw):
    """
    Simplified Volt-Watt curve:
    full output up to 1.05 pu, linear reduction to zero at 1.10 pu.
    """
    if voltage_pu <= 1.05:
        return p_available_mw
    if voltage_pu >= 1.10:
        return 0.0

    factor = (1.10 - voltage_pu) / 0.05
    return p_available_mw * factor


# ---------------------------------------------------------------------
# 3. LOAD-FLOW RUNNER AND RESULT EXTRACTION
# ---------------------------------------------------------------------

def run_load_flow(net):
    pp.runpp(
        net,
        algorithm="nr",
        init="auto",
        tolerance_mva=1e-8,
        max_iteration=30
    )


def extract_results(net, b1, b2, b3, scenario,
                    pv_available_mw, control_note):
    run_load_flow(net)

    pv_index = net.sgen.index[0]
    grid_p = float(net.res_ext_grid.p_mw.iloc[0])
    line_losses = float(net.res_line.pl_mw.sum())
    transformer_losses = float(net.res_trafo.pl_mw.sum())

    voltages = [
        float(net.res_bus.vm_pu.at[b1]),
        float(net.res_bus.vm_pu.at[b2]),
        float(net.res_bus.vm_pu.at[b3])
    ]

    p_actual = float(net.sgen.at[pv_index, "p_mw"])
    q_actual = float(net.sgen.at[pv_index, "q_mvar"])

    return {
        "scenario": scenario,
        "control_note": control_note,
        "pv_available_mw": pv_available_mw,
        "pv_actual_mw": p_actual,
        "pv_curtailed_mw": max(pv_available_mw - p_actual, 0.0),
        "pv_q_mvar": q_actual,
        "bus1_voltage_pu": voltages[0],
        "bus2_voltage_pu": voltages[1],
        "bus3_voltage_pu": voltages[2],
        "minimum_voltage_pu": min(voltages),
        "maximum_voltage_pu": max(voltages),
        "grid_active_power_mw": grid_p,
        "line_losses_mw": line_losses,
        "transformer_losses_mw": transformer_losses,
        "total_losses_mw": line_losses + transformer_losses,
        "line1_loading_percent": float(net.res_line.loading_percent.iloc[0]),
        "line2_loading_percent": float(net.res_line.loading_percent.iloc[1]),
        "transformer_loading_percent": float(net.res_trafo.loading_percent.iloc[0]),
        "voltage_limit_status": (
            "Within 0.95-1.05 pu"
            if min(voltages) >= VOLTAGE_MIN_PU
            and max(voltages) <= VOLTAGE_MAX_PU
            else "Outside 0.95-1.05 pu"
        )
    }


# ---------------------------------------------------------------------
# 4. SCENARIO A - UNITY POWER FACTOR
# ---------------------------------------------------------------------

results = []

net, b1, b2, b3 = build_network(
    pv_mw=PV_AVAILABLE_MW,
    pv_q_mvar=0.0
)
results.append(
    extract_results(
        net, b1, b2, b3,
        "A - Unity PF",
        PV_AVAILABLE_MW,
        "Q = 0 MVAr"
    )
)


# ---------------------------------------------------------------------
# 5. SCENARIO B - FIXED REACTIVE-POWER ABSORPTION
# ---------------------------------------------------------------------

fixed_q_absorption_mvar = 0.50
q_limit = inverter_q_limit(PV_AVAILABLE_MW)
fixed_q_absorption_mvar = min(fixed_q_absorption_mvar, q_limit)

net, b1, b2, b3 = build_network(
    pv_mw=PV_AVAILABLE_MW,
    pv_q_mvar=-fixed_q_absorption_mvar
)
results.append(
    extract_results(
        net, b1, b2, b3,
        "B - Fixed Q absorption",
        PV_AVAILABLE_MW,
        f"Q = {-fixed_q_absorption_mvar:.3f} MVAr"
    )
)


# ---------------------------------------------------------------------
# 6. SCENARIO C - ITERATIVE VOLT-VAR CONTROL
# ---------------------------------------------------------------------

net, b1, b2, b3 = build_network(
    pv_mw=PV_AVAILABLE_MW,
    pv_q_mvar=0.0
)
pv_index = net.sgen.index[0]
previous_q = 0.0
volt_var_converged = False

for iteration in range(50):
    run_load_flow(net)
    measured_voltage = float(net.res_bus.vm_pu.at[b3])

    q_target = volt_var_control(
        measured_voltage,
        float(net.sgen.at[pv_index, "p_mw"])
    )

    # Damping improves numerical stability of the outer control iteration.
    q_new = 0.5 * previous_q + 0.5 * q_target
    net.sgen.at[pv_index, "q_mvar"] = q_new

    if abs(q_new - previous_q) < 1e-4:
        volt_var_converged = True
        break

    previous_q = q_new

# Final load flow using the final Q command.
run_load_flow(net)
results.append(
    extract_results(
        net, b1, b2, b3,
        "C - Volt-VAR",
        PV_AVAILABLE_MW,
        f"Outer iterations={iteration + 1}; converged={volt_var_converged}"
    )
)


# ---------------------------------------------------------------------
# 7. SCENARIO D - VOLT-WATT CONTROL
# ---------------------------------------------------------------------

net, b1, b2, b3 = build_network(
    pv_mw=PV_AVAILABLE_MW,
    pv_q_mvar=0.0
)
pv_index = net.sgen.index[0]
volt_watt_iterations = 0

# Conservative monotonic curtailment: output can be reduced, but is not
# automatically restored during this one-directional control sweep.
for iteration in range(20):
    run_load_flow(net)
    measured_voltage = float(net.res_bus.vm_pu.at[b3])
    p_current = float(net.sgen.at[pv_index, "p_mw"])

    p_target = volt_watt_control(
        measured_voltage,
        PV_AVAILABLE_MW
    )
    p_new = min(p_current, p_target)
    volt_watt_iterations = iteration + 1

    if abs(p_new - p_current) < 1e-4:
        break

    net.sgen.at[pv_index, "p_mw"] = p_new

run_load_flow(net)
results.append(
    extract_results(
        net, b1, b2, b3,
        "D - Volt-Watt",
        PV_AVAILABLE_MW,
        f"Control iterations={volt_watt_iterations}"
    )
)


# ---------------------------------------------------------------------
# 8. EXPORT AND DISPLAY RESULTS
# ---------------------------------------------------------------------

df = pd.DataFrame(results)
output_csv = "results/day9_inverter_control_comparison.csv"
df.to_csv(output_csv, index=False)

print("\nDAY 9 - PV INVERTER CONTROL COMPARISON")
print(df.to_string(index=False))
print(f"\nResults saved to: {output_csv}")


# ---------------------------------------------------------------------
# 9. GRAPH 1 - VOLTAGE COMPARISON
# ---------------------------------------------------------------------

x = df["scenario"]

plt.figure(figsize=(11, 6))
plt.plot(x, df["bus1_voltage_pu"], marker="o", label="Bus 1")
plt.plot(x, df["bus2_voltage_pu"], marker="s", label="Bus 2")
plt.plot(x, df["bus3_voltage_pu"], marker="^", label="Bus 3")
plt.axhline(1.00, linestyle="--", label="1.00 pu reference")
plt.axhline(1.05, linestyle=":", label="Upper study limit")
plt.axhline(0.95, linestyle=":", label="Lower study limit")
plt.ylabel("Voltage (pu)")
plt.title("Day 9 - Voltage Comparison Under Inverter Controls")
plt.xticks(rotation=15, ha="right")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("figures/day9_voltage_comparison.png", dpi=300)
plt.show()


# ---------------------------------------------------------------------
# 10. GRAPH 2 - REACTIVE POWER CONTROL
# ---------------------------------------------------------------------

plt.figure(figsize=(10, 5))
plt.bar(df["scenario"], df["pv_q_mvar"])
plt.axhline(0, linestyle="--")
plt.ylabel("PV inverter reactive power (MVAr)")
plt.title("Day 9 - Reactive Power Injection / Absorption")
plt.xticks(rotation=15, ha="right")
plt.grid(axis="y")
plt.tight_layout()
plt.savefig("figures/day9_reactive_power_control.png", dpi=300)
plt.show()


# ---------------------------------------------------------------------
# 11. GRAPH 3 - PV CURTAILMENT
# ---------------------------------------------------------------------

plt.figure(figsize=(10, 5))
plt.bar(df["scenario"], df["pv_curtailed_mw"])
plt.ylabel("PV active-power curtailment (MW)")
plt.title("Day 9 - PV Active-Power Curtailment")
plt.xticks(rotation=15, ha="right")
plt.grid(axis="y")
plt.tight_layout()
plt.savefig("figures/day9_pv_curtailment.png", dpi=300)
plt.show()


# ---------------------------------------------------------------------
# 12. GRAPH 4 - SYSTEM LOSSES
# ---------------------------------------------------------------------

plt.figure(figsize=(10, 5))
plt.bar(df["scenario"], df["total_losses_mw"])
plt.ylabel("Total active-power losses (MW)")
plt.title("Day 9 - Total Network Losses")
plt.xticks(rotation=15, ha="right")
plt.grid(axis="y")
plt.tight_layout()
plt.savefig("figures/day9_total_losses.png", dpi=300)
plt.show()

print("\nDay 9 simulation completed.")
print("Check the CSV and all four graphs before interpreting the results.")
