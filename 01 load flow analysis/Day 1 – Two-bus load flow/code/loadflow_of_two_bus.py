import pandapower as pp
from pathlib import Path

# Create an empty network
net = pp.create_empty_network()

# Create buses: 20 kV source bus and 20 kV load bus
bus1 = pp.create_bus(net, vn_kv=20.0, name="Source Bus")
bus2 = pp.create_bus(net, vn_kv=20.0, name="Load Bus")

# Connect the source bus to an external grid
pp.create_ext_grid(net, bus=bus1, vm_pu=1.0, name="Grid")

# Create a line between the buses
pp.create_line_from_parameters(
    net,
    from_bus=bus1,
    to_bus=bus2,
    length_km=5.0,
    r_ohm_per_km=0.4,
    x_ohm_per_km=0.3,
    c_nf_per_km=10.0,
    max_i_ka=0.4,
    name="Line 1"
)

# Add a load at Bus 2: 2 MW and 0.5 MVAr
pp.create_load(net, bus=bus2, p_mw=2.0, q_mvar=0.5, name="Load")

# Run load flow
pp.runpp(net)

# Create a results folder beside this Python script
results_dir = Path(__file__).resolve().parent / "Load_Flow_Results"
results_dir.mkdir(parents=True, exist_ok=True)

# Select and save result tables as CSV files
bus_results = net.res_bus[["vm_pu", "va_degree"]]
line_results = net.res_line[["p_from_mw", "q_from_mvar", "pl_mw", "ql_mvar", "loading_percent"]]
ext_grid_results = net.res_ext_grid[["p_mw", "q_mvar"]]

bus_results.to_csv(results_dir / "Bus_Results.csv", index=True)
line_results.to_csv(results_dir / "Line_Results.csv", index=True)
ext_grid_results.to_csv(results_dir / "External_Grid_Results.csv", index=True)

# Save a readable text report
report_path = results_dir / "Load_Flow_Report.txt"
with report_path.open("w", encoding="utf-8") as report:
    report.write("TWO-BUS LOAD FLOW ANALYSIS REPORT\n")
    report.write("=" * 40 + "\n\n")
    report.write("Bus Results\n")
    report.write(bus_results.to_string())
    report.write("\n\nLine Results\n")
    report.write(line_results.to_string())
    report.write("\n\nExternal Grid Results\n")
    report.write(ext_grid_results.to_string())
    report.write("\n")

# Also display the results in the terminal
print("\nBus results:")
print(bus_results)

print("\nLine results:")
print(line_results)

print("\nExternal grid results:")
print(ext_grid_results)

print(f"\nResults saved successfully in:\n{results_dir}")
