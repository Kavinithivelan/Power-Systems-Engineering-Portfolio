  
import pandas as pd
import matplotlib.pyplot as plt
import os

os.makedirs("figures", exist_ok=True)

df = pd.read_csv("../results/method_comparison.csv")

plt.figure(figsize=(8, 5))

plt.plot(
    df["Bus"],
    df["NR_Voltage_pu"],
    marker="o",
    label="Newton-Raphson"
)

plt.plot(
    df["Bus"],
    df["GS_Voltage_pu"],
    marker="s",
    linestyle="--",
    label="Gauss-Seidel"
)

plt.xlabel("Bus")
plt.ylabel("Voltage Magnitude (p.u.)")
plt.title("Load Flow Method Comparison")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    "figures/method_comparison.png",
    dpi=300
)

plt.show()
