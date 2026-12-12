
import os
import pandas as pd
import pandapower as pp

# Create output folders
os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)


def build_network():
    """Build the three-bus radial feeder."""

    net = pp.create_empty_network(
        name="Three Bus Radial Feeder",
        f_hz=50
    )

    # Create 20 kV buses
    b1 = pp.create_bus(net, vn_kv=20, name="Bus 1 - Slack")
    b2 = pp.create_bus(net, vn_kv=20, name="Bus 2 - Load")
    b3 = pp.create_bus(net, vn_kv=20, name="Bus 3 - Load")

    # External grid: slack bus
    pp.create_ext_grid(
        net,
        bus=b1,
        vm_pu=1.0,
        va_degree=0,
        name="Grid Source"
    )

    # Line 1-2: 5 km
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

    # Line 2-3: 3 km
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

    # Constant P-Q loads
    pp.create_load(
        net,
        bus=b2,
        p_mw=1.0,
        q_mvar=0.3,
        name="Load 2"
    )

    pp.create_load(
        net,
        bus=b3,
        p_mw=2.0,
        q_mvar=0.5,
        name="Load 3"
    )

    return net


def run_method(method, max_iteration):
    net = build_network()

    try:
        pp.runpp(
            net,
            algorithm=method,
            init="flat",
            max_iteration=max_iteration,
            tolerance_mva=1e-8,
            calculate_voltage_angles=True
        )

        print(f"\n{method.upper()} converged:",
              net.converged)

        bus_results = net.res_bus.copy()
        line_results = net.res_line.copy()
        source_results = net.res_ext_grid.copy()

        return net, bus_results, line_results, source_results

    except Exception as error:
        print(f"\n{method.upper()} failed:", error)
        return None, None, None, None


# Run Newton-Raphson
nr_net, nr_bus, nr_line, nr_source = run_method(
    "nr", 50
)

# Run Gauss-Seidel
gs_net, gs_bus, gs_line, gs_source = run_method(
    "gs", 1000
)


# Save Newton-Raphson results
if nr_net is not None and nr_net.converged:

    nr_bus.to_csv("results/nr_bus_results.csv")
    nr_line.to_csv("results/nr_line_results.csv")
    nr_source.to_csv("results/nr_source_results.csv")

    print("\nNEWTON-RAPHSON BUS RESULTS")
    print(nr_bus)

    print("\nNEWTON-RAPHSON LINE RESULTS")
    print(nr_line)

    print("\nNEWTON-RAPHSON SOURCE RESULTS")
    print(nr_source)


# Save Gauss-Seidel results
if gs_net is not None and gs_net.converged:

    gs_bus.to_csv("results/gs_bus_results.csv")
    gs_line.to_csv("results/gs_line_results.csv")
    gs_source.to_csv("results/gs_source_results.csv")

    print("\nGAUSS-SEIDEL BUS RESULTS")
    print(gs_bus)


# Compare bus voltage magnitudes
if (nr_net is not None and nr_net.converged
        and gs_net is not None and gs_net.converged):

    comparison = pd.DataFrame({
        "Bus": ["Bus 1", "Bus 2", "Bus 3"],
        "NR_Voltage_pu": nr_bus["vm_pu"].values,
        "GS_Voltage_pu": gs_bus["vm_pu"].values,
        "NR_Angle_degree": nr_bus["va_degree"].values,
        "GS_Angle_degree": gs_bus["va_degree"].values
    })

    comparison.to_csv(
        "results/method_comparison.csv",
        index=False
    )

    print("\nMETHOD COMPARISON")
    print(comparison)

    print("\nVoltage differences:")
    print(
        nr_bus["vm_pu"].values -
        gs_bus["vm_pu"].values
    )
