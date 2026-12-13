
import pandapower as pp
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

RESULTS.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)

def build_network(cap_bus=None, qcap_mvar=0.0):

    net = pp.create_empty_network(
        name="Day 5 Reactive Power Compensation"
    )

    b1 = pp.create_bus(net, vn_kv=20, name="Bus 1")
    b2 = pp.create_bus(net, vn_kv=20, name="Bus 2")
    b3 = pp.create_bus(net, vn_kv=20, name="Bus 3")

    pp.create_ext_grid(
        net, bus=b1, vm_pu=1.0, name="Slack"
    )

    pp.create_line_from_parameters(
        net, from_bus=b1, to_bus=b2,
        length_km=5,
        r_ohm_per_km=0.4,
        x_ohm_per_km=0.3,
        c_nf_per_km=0,
        max_i_ka=0.4,
        name="Line 1-2"
    )

    pp.create_line_from_parameters(
        net, from_bus=b2, to_bus=b3,
        length_km=3,
        r_ohm_per_km=0.4,
        x_ohm_per_km=0.3,
        c_nf_per_km=0,
        max_i_ka=0.4,
        name="Line 2-3"
    )

    pp.create_load(
        net, bus=b2,
        p_mw=1.0, q_mvar=0.3,
        name="Load 2"
    )

    pp.create_load(
        net, bus=b3,
        p_mw=2.0, q_mvar=0.5,
        name="Load 3"
    )

    if cap_bus is not None and qcap_mvar > 0:
        pp.create_shunt(
            net,
            bus=cap_bus,
            q_mvar=-qcap_mvar,
            p_mw=0.0,
            name="Capacitor Bank"
        )

    return net, [b1, b2, b3]


def run_case(name, cap_bus=None, qcap_mvar=0.0):

    net, buses = build_network(cap_bus, qcap_mvar)

    pp.runpp(
        net,
        algorithm="nr",
        max_iteration=30,
        tolerance_mva=1e-8
    )

    if not net.converged:
        raise RuntimeError(f"{name}: Load flow did not converge")

    return {
        "Case": name,
        "Bus 1 Voltage (pu)": net.res_bus.vm_pu.at[buses[0]],
        "Bus 2 Voltage (pu)": net.res_bus.vm_pu.at[buses[1]],
        "Bus 3 Voltage (pu)": net.res_bus.vm_pu.at[buses[2]],
        "Grid P (MW)": net.res_ext_grid.p_mw.sum(),
        "Grid Q (MVAr)": net.res_ext_grid.q_mvar.sum(),
        "Line Loss (MW)": net.res_line.pl_mw.sum(),
        "Line Loss (kW)": net.res_line.pl_mw.sum() * 1000,
        "Grid PF": (
            abs(net.res_ext_grid.p_mw.sum()) /
            np.hypot(
                net.res_ext_grid.p_mw.sum(),
                net.res_ext_grid.q_mvar.sum()
            )
        )
    }


# Calculate theoretical capacitor requirement
P = 3.0
Q = 0.8
target_pf = 0.98

Qc = Q - P * np.tan(np.arccos(target_pf))

print(f"Required theoretical compensation: {Qc*1000:.2f} kVAr")

# Run comparison cases
results = []

results.append(run_case("Without Compensation"))

results.append(
    run_case(
        "Capacitor at Bus 2",
        cap_bus=1,
        qcap_mvar=Qc
    )
)

results.append(
    run_case(
        "Capacitor at Bus 3",
        cap_bus=2,
        qcap_mvar=Qc
    )
)

# Split compensation equally
results.append(
    run_case(
        "Split Compensation at Bus 2",
        cap_bus=1,
        qcap_mvar=Qc / 2
    )
)

results.append(
    run_case(
        "Split Compensation at Bus 3",
        cap_bus=2,
        qcap_mvar=Qc / 2
    )
)

df = pd.DataFrame(results)

# The split cases above are separate cases.
# Run a combined distributed compensation case.
net, buses = build_network()
pp.create_shunt(net, bus=buses[1], q_mvar=-Qc/2)
pp.create_shunt(net, bus=buses[2], q_mvar=-Qc/2)
pp.runpp(net, algorithm="nr", tolerance_mva=1e-8)

distributed = {
    "Case": "Distributed Compensation",
    "Bus 1 Voltage (pu)": net.res_bus.vm_pu.at[buses[0]],
    "Bus 2 Voltage (pu)": net.res_bus.vm_pu.at[buses[1]],
    "Bus 3 Voltage (pu)": net.res_bus.vm_pu.at[buses[2]],
    "Grid P (MW)": net.res_ext_grid.p_mw.sum(),
    "Grid Q (MVAr)": net.res_ext_grid.q_mvar.sum(),
    "Line Loss (MW)": net.res_line.pl_mw.sum(),
    "Line Loss (kW)": net.res_line.pl_mw.sum() * 1000,
    "Grid PF": abs(net.res_ext_grid.p_mw.sum()) /
        np.hypot(
            net.res_ext_grid.p_mw.sum(),
            net.res_ext_grid.q_mvar.sum()
        )
}

df = pd.concat(
    [df, pd.DataFrame([distributed])],
    ignore_index=True
)

df.to_csv(RESULTS / "compensation_comparison.csv", index=False)

print("\nCOMPENSATION COMPARISON")
print(df.round(5).to_string(index=False))

# Voltage comparison
voltage_columns = [
    "Bus 1 Voltage (pu)",
    "Bus 2 Voltage (pu)",
    "Bus 3 Voltage (pu)"
]

ax = df.set_index("Case")[voltage_columns].plot(
    kind="bar", figsize=(11, 6)
)

ax.set_ylabel("Voltage (pu)")
ax.set_title("Bus Voltage Before and After Compensation")
ax.axhline(1.0, linestyle="--")
ax.grid(axis="y")
plt.xticks(rotation=25, ha="right")
plt.tight_layout()
plt.savefig(FIGURES / "voltage_comparison.png", dpi=200)
plt.close()

# Loss comparison
plt.figure(figsize=(10, 5))
plt.bar(df["Case"], df["Line Loss (kW)"])
plt.ylabel("Active power loss (kW)")
plt.title("Feeder Loss Comparison")
plt.xticks(rotation=25, ha="right")
plt.grid(axis="y")
plt.tight_layout()
plt.savefig(FIGURES / "loss_comparison.png", dpi=200)
plt.close()

print("\nFiles exported successfully.")
