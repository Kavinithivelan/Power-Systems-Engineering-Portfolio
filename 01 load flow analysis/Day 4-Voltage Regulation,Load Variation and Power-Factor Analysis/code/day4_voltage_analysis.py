
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pandapower as pp

# Output folders
os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)

BASE_P = 100
V_KV = 20

# Build and solve one network case
def run_case(load_multiplier=1.0, target_pf=None):

    net = pp.create_empty_network(
        sn_mva=BASE_P,
        f_hz=50
    )

    b1 = pp.create_bus(net, vn_kv=V_KV, name="Bus 1")
    b2 = pp.create_bus(net, vn_kv=V_KV, name="Bus 2")
    b3 = pp.create_bus(net, vn_kv=V_KV, name="Bus 3")

    pp.create_ext_grid(
        net, bus=b1, vm_pu=1.0, va_degree=0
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

    # Original active loads
    p2 = 1.0 * load_multiplier
    p3 = 2.0 * load_multiplier

    if target_pf is None:
        # Preserve original load power factor
        q2 = 0.3 * load_multiplier
        q3 = 0.5 * load_multiplier
    else:
        # Set common overall lagging PF
        total_p = p2 + p3
        total_q = total_p * np.tan(
            np.arccos(target_pf)
        )
        q2 = total_q * (p2 / total_p)
        q3 = total_q * (p3 / total_p)

    pp.create_load(net, b2, p_mw=p2, q_mvar=q2)
    pp.create_load(net, b3, p_mw=p3, q_mvar=q3)

    pp.runpp(
        net,
        algorithm="nr",
        init="flat",
        tolerance_mva=1e-8,
        max_iteration=30
    )

    if not net.converged:
        raise RuntimeError("Load flow did not converge.")

    return net


# A. Load variation study
load_factors = [0.50, 0.75, 1.00, 1.25, 1.50, 2.00]
load_results = []

for factor in load_factors:

    net = run_case(load_multiplier=factor)

    load_results.append({
        "Load_Multiplier": factor,
        "Total_P_MW": net.load.p_mw.sum(),
        "Total_Q_MVAr": net.load.q_mvar.sum(),
        "Bus2_V_pu": net.res_bus.vm_pu.iloc[1],
        "Bus3_V_pu": net.res_bus.vm_pu.iloc[2],
        "Total_Line_Loss_MW": net.res_line.pl_mw.sum(),
        "Maximum_Line_Loading_percent":
            net.res_line.loading_percent.max()
    })

load_df = pd.DataFrame(load_results)
load_df.to_csv("results/load_variation.csv", index=False)


# B. Power-factor study at fixed 3 MW
pf_values = [1.00, 0.95, 0.90, 0.85]
pf_results = []

for pf in pf_values:

    net = run_case(
        load_multiplier=1.0,
        target_pf=pf
    )

    pf_results.append({
        "Target_PF": pf,
        "Total_P_MW": net.load.p_mw.sum(),
        "Total_Q_MVAr": net.load.q_mvar.sum(),
        "Bus2_V_pu": net.res_bus.vm_pu.iloc[1],
        "Bus3_V_pu": net.res_bus.vm_pu.iloc[2],
        "Total_Line_Loss_MW": net.res_line.pl_mw.sum(),
        "Maximum_Line_Loading_percent":
            net.res_line.loading_percent.max()
    })

pf_df = pd.DataFrame(pf_results)
pf_df.to_csv("results/power_factor_study.csv", index=False)


# C. No-load voltage and baseline full-load voltage
no_load_net = run_case(load_multiplier=0.0)
full_load_net = run_case(load_multiplier=1.0)

v_no_load = no_load_net.res_bus.vm_pu.iloc[2]
v_full_load = full_load_net.res_bus.vm_pu.iloc[2]

voltage_regulation_percent = (
    (v_no_load - v_full_load) / v_full_load
) * 100

pd.DataFrame([{
    "Bus": "Bus 3",
    "No_Load_V_pu": v_no_load,
    "Full_Load_V_pu": v_full_load,
    "Voltage_Regulation_percent":
        voltage_regulation_percent
}]).to_csv(
    "results/voltage_regulation.csv",
    index=False
)


# D. Graph 1: Load variation vs Bus 3 voltage
plt.figure(figsize=(8, 5))
plt.plot(
    load_df["Load_Multiplier"],
    load_df["Bus3_V_pu"],
    marker="o"
)
plt.xlabel("Load Multiplier")
plt.ylabel("Bus 3 Voltage (p.u.)")
plt.title("Load Variation vs Bus 3 Voltage")
plt.grid(True)
plt.tight_layout()
plt.savefig("figures/load_vs_voltage.png", dpi=300)
plt.close()


# E. Graph 2: Power factor vs Bus 3 voltage
plt.figure(figsize=(8, 5))
plt.plot(
    pf_df["Target_PF"],
    pf_df["Bus3_V_pu"],
    marker="s"
)
plt.xlabel("Target Lagging Power Factor")
plt.ylabel("Bus 3 Voltage (p.u.)")
plt.title("Power Factor vs Bus 3 Voltage")
plt.grid(True)
plt.tight_layout()
plt.savefig("figures/pf_vs_voltage.png", dpi=300)
plt.close()


# F. Graph 3: Power factor vs line losses
plt.figure(figsize=(8, 5))
plt.plot(
    pf_df["Target_PF"],
    pf_df["Total_Line_Loss_MW"],
    marker="o"
)
plt.xlabel("Target Lagging Power Factor")
plt.ylabel("Total Line Active Loss (MW)")
plt.title("Power Factor vs Line Losses")
plt.grid(True)
plt.tight_layout()
plt.savefig("figures/pf_vs_losses.png", dpi=300)
plt.close()


print("\nLOAD VARIATION RESULTS")
print(load_df.to_string(index=False))

print("\nPOWER FACTOR RESULTS")
print(pf_df.to_string(index=False))

print("\nVOLTAGE REGULATION")
print(f"No-load Bus 3 voltage: {v_no_load:.6f} p.u.")
print(f"Full-load Bus 3 voltage: {v_full_load:.6f} p.u.")
print(
    f"Voltage regulation: "
    f"{voltage_regulation_percent:.4f}%"
)

print("\nDay 4 simulation completed successfully.")
