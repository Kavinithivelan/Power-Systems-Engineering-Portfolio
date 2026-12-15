
import copy
import os
import pandas as pd
import pandapower as pp
import matplotlib.pyplot as plt

os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)


def build_network(tap_position=0, capacitor_mvar=0.0):

    net = pp.create_empty_network(f_hz=50)

    hv_bus = pp.create_bus(net, vn_kv=110, name="110 kV Grid")
    bus1 = pp.create_bus(net, vn_kv=20, name="Bus 1")
    bus2 = pp.create_bus(net, vn_kv=20, name="Bus 2")
    bus3 = pp.create_bus(net, vn_kv=20, name="Bus 3")

    pp.create_ext_grid(
        net, bus=hv_bus, vm_pu=1.0, name="Grid"
    )

    pp.create_transformer_from_parameters(
        net,
        hv_bus=hv_bus,
        lv_bus=bus1,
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
        net, bus1, bus2,
        length_km=5,
        r_ohm_per_km=0.4,
        x_ohm_per_km=0.3,
        c_nf_per_km=0,
        max_i_ka=0.4,
        name="Line 1-2"
    )

    pp.create_line_from_parameters(
        net, bus2, bus3,
        length_km=3,
        r_ohm_per_km=0.4,
        x_ohm_per_km=0.3,
        c_nf_per_km=0,
        max_i_ka=0.4,
        name="Line 2-3"
    )

    pp.create_load(
        net, bus2, p_mw=1.0, q_mvar=0.3,
        name="Load 2"
    )

    pp.create_load(
        net, bus3, p_mw=2.0, q_mvar=0.5,
        name="Load 3"
    )

    # Negative q_mvar represents capacitive injection.
    if capacitor_mvar > 0:
        pp.create_shunt(
            net,
            bus=bus3,
            q_mvar=-capacitor_mvar,
            p_mw=0,
            name="Bus 3 Capacitor Bank"
        )

    return net, bus1, bus2, bus3


def evaluate_case(tap, capacitor):

    net, bus1, bus2, bus3 = build_network(
        tap_position=tap,
        capacitor_mvar=capacitor
    )

    pp.runpp(
        net,
        algorithm="nr",
        init="auto",
        tolerance_mva=1e-8,
        max_iteration=30
    )

    v1 = net.res_bus.vm_pu.at[bus1]
    v2 = net.res_bus.vm_pu.at[bus2]
    v3 = net.res_bus.vm_pu.at[bus3]

    line_losses = net.res_line.pl_mw.sum()
    transformer_loss = net.res_trafo.pl_mw.sum()
    total_losses = line_losses + transformer_loss

    return {
        "tap_position": tap,
        "capacitor_mvar": capacitor,
        "bus1_voltage_pu": v1,
        "bus2_voltage_pu": v2,
        "bus3_voltage_pu": v3,
        "minimum_voltage_pu": min(v1, v2, v3),
        "maximum_voltage_pu": max(v1, v2, v3),
        "line_losses_mw": line_losses,
        "transformer_losses_mw": transformer_loss,
        "total_losses_mw": total_losses,
        "transformer_loading_percent":
            net.res_trafo.loading_percent.iloc[0],
        "line1_loading_percent":
            net.res_line.loading_percent.iloc[0],
        "line2_loading_percent":
            net.res_line.loading_percent.iloc[1]
    }


# Compare four voltage-control strategies.

scenarios = [
    ("No compensation", 0, 0.0),
    ("OLTC only", None, 0.0),
    ("Capacitor only", 0, 0.15),
    ("Coordinated control", None, None)
]

results = []

for scenario, fixed_tap, fixed_cap in scenarios:

    if fixed_tap is not None:
        results.append(
            {"scenario": scenario,
             **evaluate_case(fixed_tap, fixed_cap)}
        )

    else:
        candidates = []

        if scenario == "OLTC only":
            capacitor_values = [0.0]
        else:
            capacitor_values = [0.0, 0.15, 0.30]

        for tap in range(-8, 9):
            for cap in capacitor_values:

                result = evaluate_case(tap, cap)

                # Enforce the study voltage limits.
                feasible = (
                    result["minimum_voltage_pu"] >= 0.95
                    and result["maximum_voltage_pu"] <= 1.05
                )

                if feasible:
                    # Minimize maximum deviation from 1.0 pu.
                    objective = max(
                        abs(result["bus1_voltage_pu"] - 1.0),
                        abs(result["bus2_voltage_pu"] - 1.0),
                        abs(result["bus3_voltage_pu"] - 1.0)
                    )

                    candidates.append((objective, result))

        if candidates:
            best = min(candidates, key=lambda item: item[0])[1]
            results.append(
                {"scenario": scenario, **best}
            )
        else:
            print(f"No feasible solution found for {scenario}")


df = pd.DataFrame(results)
df.to_csv("results/day7_voltage_control_comparison.csv",
          index=False)

print("\nDAY 7 VOLTAGE CONTROL RESULTS")
print(df.to_string(index=False))

# Voltage comparison graph.

if not df.empty:

    x = range(len(df))

    plt.figure(figsize=(10, 6))
    plt.plot(x, df["bus1_voltage_pu"], marker="o",
             label="Bus 1")
    plt.plot(x, df["bus2_voltage_pu"], marker="s",
             label="Bus 2")
    plt.plot(x, df["bus3_voltage_pu"], marker="^",
             label="Bus 3")

    plt.axhline(1.0, linestyle="--", label="1.0 pu reference")
    plt.axhline(0.95, linestyle=":", label="0.95 pu limit")
    plt.axhline(1.05, linestyle=":", label="1.05 pu limit")

    plt.xticks(x, df["scenario"], rotation=15)
    plt.ylabel("Voltage (pu)")
    plt.title("Day 7 - Coordinated Voltage Control")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "figures/day7_voltage_control_comparison.png",
        dpi=300
    )
    plt.show()

    # Loss comparison graph.

    plt.figure(figsize=(9, 5))
    plt.bar(df["scenario"], df["total_losses_mw"])
    plt.ylabel("Total active power losses (MW)")
    plt.title("Day 7 - Power Loss Comparison")
    plt.xticks(rotation=15)
    plt.grid(axis="y")
    plt.tight_layout()

    plt.savefig(
        "figures/day7_loss_comparison.png",
        dpi=300
    )
    plt.show()

print("\nDay 7 simulation completed.")
