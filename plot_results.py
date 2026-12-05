# Plots the results from data.csv for your report
# pip install pandas matplotlib numpy
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data.csv", names=["t", "v", "left", "right", "mode"])
names = {0: "MOVE", 1: "SEEK SUN", 2: "CHARGE"}

fig, ax = plt.subplots(3, 1, figsize=(9, 10), sharex=True)

# 1) battery voltage + regression line
ax[0].plot(df["t"], df["v"], label="Measured")
if len(df) > 2:
    a, b = np.polyfit(df["t"], df["v"], 1)
    ax[0].plot(df["t"], a * df["t"] + b, "r--", label="Linear Regression")
ax[0].set_ylabel("Voltage (V)"); ax[0].set_title("Battery discharge"); ax[0].legend()

# 2) light sensors
ax[1].plot(df["t"], df["left"], label="Left LDR")
ax[1].plot(df["t"], df["right"], label="Right LDR")
ax[1].set_ylabel("Light"); ax[1].set_title("Light sensors"); ax[1].legend()

# 3) decision tree modes over time
ax[2].step(df["t"], df["mode"], where="post")
ax[2].set_yticks([0, 1, 2]); ax[2].set_yticklabels([names[i] for i in (0, 1, 2)])
ax[2].set_xlabel("Time (s)"); ax[2].set_title("Car mode (Decision Tree)")

plt.tight_layout()
plt.savefig("results.png", dpi=150)
plt.show()
