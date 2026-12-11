
import pandapower as pp

# 1. Create network
net = pp.create_empty_network(
    name="Day 2 Three Bus Network",
    f_hz=50
)

# 2. Create three buses
b1 = pp.create_bus(net, vn_kv=20, name="Bus 1 - Slack")
b2 = pp.create_bus(net, vn_kv=20, name="Bus 2 - Load")
b3 = pp.create_bus(net, vn_kv=20, name="Bus 3 - Load")

# 3. Define slack bus
pp.create_ext_grid(
    net, bus=b1,
    vm_pu=1.0,
    va_degree=0,
    name="Grid Source"
)

# 4. Define line 1-2
pp.create_line_from_parameters(
    net,
    from_bus=b1,
    to_bus=b2,
    length_km=5,
    r_ohm_per_km=0.4,
    x_ohm_per_km=0.3,
    c_nf_per_km=0,
    max_i_ka=0.4,
    name="Line 1-2"
)

# 5. Define line 2-3
pp.create_line_from_parameters(
    net,
    from_bus=b2,
    to_bus=b3,
    length_km=3,
    r_ohm_per_km=0.4,
    x_ohm_per_km=0.3,
    c_nf_per_km=0,
    max_i_ka=0.4,
    name="Line 2-3"
)

# 6. Define loads
pp.create_load(
    net, bus=b2,
    p_mw=1.0,
    q_mvar=0.3,
    name="Load 1"
)

pp.create_load(
    net, bus=b3,
    p_mw=2.0,
    q_mvar=0.5,
    name="Load 2"
)

# 7. Run load flow
pp.runpp(net)

# 8. Display bus results
print("\nBUS RESULTS")
print(net.res_bus[
    ["vm_pu", "va_degree", "p_mw", "q_mvar"]
].round(5))

# 9. Display line results
print("\nLINE RESULTS")
print(net.res_line[
    ["p_from_mw", "q_from_mvar",
     "pl_mw", "ql_mvar", "loading_percent"]
].round(5))

# 10. Display source results
print("\nSOURCE RESULTS")
print(net.res_ext_grid.round(5))

# 11. System summary
print("\nSYSTEM SUMMARY")
print("Total load P:", net.load.p_mw.sum(), "MW")
print("Total load Q:", net.load.q_mvar.sum(), "MVAr")
print("Total line active losses:",
      net.res_line.pl_mw.sum(), "MW")
print("Converged:", net.converged)

# ==========================================
# 12. EXPORT RESULTS FOR PORTFOLIO
# ==========================================

import os
import matplotlib.pyplot as plt

# Create output folders
os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)

# Export bus results
net.res_bus.to_csv(
    "results/bus_results.csv",
    index=True
)

# Export line results
net.res_line.to_csv(
    "results/line_results.csv",
    index=True
)

# Export source results
net.res_ext_grid.to_csv(
    "results/source_results.csv",
    index=True
)

# ==========================================
# 13. CREATE VOLTAGE PROFILE GRAPH
# ==========================================

bus_names = ["Bus 1", "Bus 2", "Bus 3"]
voltages = net.res_bus.vm_pu.tolist()

plt.figure(figsize=(8, 5))
plt.plot(
    bus_names,
    voltages,
    marker="o",
    linewidth=2
)

plt.axhline(
    y=1.0,
    linestyle="--",
    label="Reference voltage"
)

plt.xlabel("Bus")
plt.ylabel("Voltage (pu)")
plt.title("Three-Bus Network Voltage Profile")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    "figures/voltage_profile.png",
    dpi=300
)

plt.close()

print("\nAll results exported successfully!")
