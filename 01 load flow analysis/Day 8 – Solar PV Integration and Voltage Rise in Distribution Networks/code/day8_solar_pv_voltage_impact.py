
import os
import pandas as pd
import pandapower as pp
import matplotlib.pyplot as plt

os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)


def build_network(pv_mw=0.0, tap_position=-2):

    net = pp.create_empty_network(f_hz=50)

    hv = pp.create_bus(net, vn_kv=110, name="Grid 110 kV")
    b1 = pp.create_bus(net, vn_kv=20, name="Bus 1")
    b2 = pp.create_bus(net, vn_kv=20, name="Bus 2")
    b3 = pp.create_bus(net, vn_kv=20, name="Bus 3")

    pp.create_ext_grid(
        net, bus=hv, vm_pu=1.0, name="Grid"
    )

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

    pp.create_load(
        net, b2,
        p_mw=1.0,
        q_mvar=0.3,
        name="Load 2"
    )

    pp.create_load(
        net, b3,
        p_mw=2.0,
        q_mvar=0.5,
        name="Load 3"
    )

    # PV represented as a unity-power-factor static generator.
    if pv_mw > 0:
        pp.create_sgen(
            net,
            bus=b3,
            p_mw=pv_mw,
            q_mvar=0.0,
            name="Solar PV"
        )

    return net, b1, b2, b3


def run_case(pv_mw):

    net, b1, b2, b3 = build_network(
        pv_mw=pv_mw,
        tap_position=-2
    )

    pp.runpp(
        net,
        algorithm="nr",
        init="auto",
        tolerance_mva=1e-8,
        max_iteration=30
    )

    # Positive ext_grid P means import from the grid.
    # Negative ext_grid P means export towards the grid.
    grid_p = net.res_ext_grid.p_mw.iloc[0]

    line_loss = net.res_line.pl_mw.sum()
    trafo_loss = net.res_trafo.pl_mw.sum()

    return {
        "pv_output_mw": pv_mw,
        "pv_penetration_percent": pv_mw / 3.0 * 100,
        "bus1_voltage_pu": net.res_bus.vm_pu.at[b1],
        "bus2_voltage_pu": net.res_bus.vm_pu.at[b2],
        "bus3_voltage_pu": net.res_bus.vm_pu.at[b3],
        "minimum_voltage_pu": net.res_bus.vm_pu.min(),
        "maximum_voltage_pu": net.res_bus.vm_pu.max(),
        "grid_active_power_mw": grid_p,
        "line_losses_mw": line_loss,
        "transformer_losses_mw": trafo_loss,
        "total_losses_mw": line_loss + trafo_loss,
        "line1_loading_percent":
            net.res_line.loading_percent.iloc[0],
        "line2_loading_percent":
            net.res_line.loading_percent.iloc[1],
        "transformer_loading_percent":
            net.res_trafo.loading_percent.iloc[0]
    }


# PV generation sweep
pv_levels = [
    0.0, 0.5, 1.0, 1.5, 2.0,
    2.5, 3.0, 3.5, 4.0, 4.5, 5.0
]

results = []

for pv in pv_levels:
    result = run_case(pv)
    results.append(result)

df = pd.DataFrame(results)

df.to_csv(
    "results/day8_solar_pv_voltage_results.csv",
    index=False
)

print("\nDAY 8 SOLAR PV VOLTAGE STUDY")
print(df.to_string(index=False))

# Check the first simulated voltage-limit violation.
violations = df[
    (df["maximum_voltage_pu"] > 1.05) |
    (df["minimum_voltage_pu"] < 0.95)
]

if violations.empty:
    print("\nNo bus voltage-limit violation in the tested PV range.")
else:
    first = violations.iloc[0]
    print("\nFirst tested PV level with a voltage violation:")
    print(f"PV output = {first['pv_output_mw']:.2f} MW")
    print(f"Maximum voltage = {first['maximum_voltage_pu']:.4f} pu")
    print(f"Minimum voltage = {first['minimum_voltage_pu']:.4f} pu")

# Plot bus voltage against PV generation.
plt.figure(figsize=(10, 6))

plt.plot(
    df["pv_output_mw"],
    df["bus1_voltage_pu"],
    marker="o",
    label="Bus 1"
)

plt.plot(
    df["pv_output_mw"],
    df["bus2_voltage_pu"],
    marker="s",
    label="Bus 2"
)

plt.plot(
    df["pv_output_mw"],
    df["bus3_voltage_pu"],
    marker="^",
    label="Bus 3"
)

plt.axhline(1.0, linestyle="--", label="1.0 pu reference")
plt.axhline(1.05, linestyle=":", label="Upper study limit")
plt.axhline(0.95, linestyle=":", label="Lower study limit")

plt.xlabel("Solar PV generation (MW)")
plt.ylabel("Bus voltage (pu)")
plt.title("Day 8 - PV Generation versus Bus Voltage")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    "figures/day8_pv_voltage_profile.png",
    dpi=300
)

plt.show()

# Plot grid import/export.
plt.figure(figsize=(9, 5))

plt.plot(
    df["pv_output_mw"],
    df["grid_active_power_mw"],
    marker="o"
)

plt.axhline(0, linestyle="--")
plt.xlabel("Solar PV generation (MW)")
plt.ylabel("Grid active power (MW)")
plt.title("Day 8 - Grid Import and Export")
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "figures/day8_grid_import_export.png",
    dpi=300
)

plt.show()

# Plot total losses.
plt.figure(figsize=(9, 5))

plt.plot(
    df["pv_output_mw"],
    df["total_losses_mw"],
    marker="o"
)

plt.xlabel("Solar PV generation (MW)")
plt.ylabel("Total active power losses (MW)")
plt.title("Day 8 - PV Generation versus Total Losses")
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "figures/day8_pv_losses.png",
    dpi=300
)

plt.show()

print("\nDay 8 simulation completed.")
