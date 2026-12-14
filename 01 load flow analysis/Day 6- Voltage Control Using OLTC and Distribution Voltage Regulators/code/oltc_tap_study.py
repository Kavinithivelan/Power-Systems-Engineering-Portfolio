
import pandapower as pp
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------------------------
# DAY 6: OLTC TAP POSITION AND VOLTAGE STUDY
# --------------------------------------------------

net = pp.create_empty_network()

# 1. Create buses
hv_bus = pp.create_bus(
    net, vn_kv=110, name="110 kV Grid Bus"
)

bus1 = pp.create_bus(
    net, vn_kv=20, name="20 kV Transformer Secondary"
)

bus2 = pp.create_bus(
    net, vn_kv=20, name="Bus 2"
)

bus3 = pp.create_bus(
    net, vn_kv=20, name="Bus 3"
)

# 2. External grid
pp.create_ext_grid(
    net, bus=hv_bus, vm_pu=1.0, name="Grid Supply"
)

# 3. Transformer with OLTC
# These are illustrative study parameters,
# not manufacturer-specific transformer data.


trafo = pp.create_transformer_from_parameters(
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

    # OLTC configuration
    tap_side="hv",
    tap_neutral=0,
    tap_min=-8,
    tap_max=8,
    tap_step_percent=1.25,
    tap_pos=0,
    tap_changer_type="Ratio",

    name="110/20 kV OLTC Transformer"
)

# 4. Create feeder lines
pp.create_line_from_parameters(
    net,
    from_bus=bus1,
    to_bus=bus2,
    length_km=5,
    r_ohm_per_km=0.4,
    x_ohm_per_km=0.3,
    c_nf_per_km=0,
    max_i_ka=0.4,
    name="Line 1-2"
)

pp.create_line_from_parameters(
    net,
    from_bus=bus2,
    to_bus=bus3,
    length_km=3,
    r_ohm_per_km=0.4,
    x_ohm_per_km=0.3,
    c_nf_per_km=0,
    max_i_ka=0.4,
    name="Line 2-3"
)

# 5. Add the original loads
pp.create_load(
    net, bus=bus2,
    p_mw=1.0, q_mvar=0.3,
    name="Load at Bus 2"
)

pp.create_load(
    net, bus=bus3,
    p_mw=2.0, q_mvar=0.5,
    name="Load at Bus 3"
)

# 6. Sweep OLTC tap positions
results = []

for tap in range(-8, 9):

    net.trafo.at[trafo, "tap_pos"] = tap

    pp.runpp(
        net,
        algorithm="nr",
        calculate_voltage_angles=True,
        max_iteration=30,
        tolerance_mva=1e-8
    )

    results.append({
        "tap_position": tap,
        "bus1_voltage_pu": net.res_bus.vm_pu.at[bus1],
        "bus2_voltage_pu": net.res_bus.vm_pu.at[bus2],
        "bus3_voltage_pu": net.res_bus.vm_pu.at[bus3],
        "transformer_loading_percent":
            net.res_trafo.loading_percent.at[trafo],
        "maximum_line_loading_percent":
            net.res_line.loading_percent.max(),
        "grid_active_power_mw":
            net.res_ext_grid.p_mw.iloc[0],
        "grid_reactive_power_mvar":
            net.res_ext_grid.q_mvar.iloc[0]
    })

# 7. Save results
df = pd.DataFrame(results)

df.to_csv(
    "day6_oltc_tap_results.csv",
    index=False
)

# 8. Identify the tap closest to 1.0 pu at Bus 3
best_index = (df["bus3_voltage_pu"] - 1.0).abs().idxmin()
best_result = df.loc[best_index]

print("\nOLTC TAP STUDY")
print(df.to_string(index=False))

print("\nTap position closest to 1.0 pu at Bus 3:")
print(best_result)

# 9. Plot voltage against tap position
plt.figure(figsize=(9, 5))

plt.plot(
    df["tap_position"],
    df["bus1_voltage_pu"],
    marker="o",
    label="Bus 1"
)

plt.plot(
    df["tap_position"],
    df["bus2_voltage_pu"],
    marker="s",
    label="Bus 2"
)

plt.plot(
    df["tap_position"],
    df["bus3_voltage_pu"],
    marker="^",
    label="Bus 3"
)

plt.axhline(
    1.0,
    linestyle="--",
    label="Reference voltage (1.0 pu)"
)

plt.xlabel("OLTC Tap Position")
plt.ylabel("Voltage (pu)")
plt.title("Bus Voltage versus OLTC Tap Position")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    "day6_oltc_voltage_profile.png",
    dpi=300
)

plt.show()
