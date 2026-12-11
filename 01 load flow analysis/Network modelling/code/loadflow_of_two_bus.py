import pandapower as pp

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

# Display results
print("\nBus results:")
print(net.res_bus[["vm_pu", "va_degree"]])

print("\nLine results:")
print(net.res_line[["p_from_mw", "q_from_mvar", "pl_mw", "ql_mvar", "loading_percent"]])

print("\nExternal grid results:")
print(net.res_ext_grid[["p_mw", "q_mvar"]])