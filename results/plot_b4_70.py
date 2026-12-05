"""Regenerate the optional comparison plot with matplotlib installed."""
import csv
import sys
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from src.open_water import open_water

with (root / "data/b4_70_chart_checks.csv").open() as stream:
    rows = list(csv.DictReader(stream))
js = [i/100 for i in range(31, 98)]
points = [open_water(diameter_m=.1, pitch_ratio=1, rpm=1200, inflow_m_s=2*j) for j in js]
fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
for ax, field in zip(axes, ("KT", "ten_KQ")):
    predicted = [p.thrust_coefficient if field == "KT" else 10*p.torque_coefficient for p in points]
    ax.plot(js, predicted, label="1975 regression")
    for source, marker in [("Smogeli_Fig2.1","o"), ("Steelandt_Fig2.8","x")]:
        data = [r for r in rows if r["source"] == source]
        ax.scatter([float(r["J"]) for r in data], [float(r[field]) for r in data],
                   marker=marker, label=source.replace("_", " "), zorder=3)
    ax.set(xlabel="Advance ratio J", ylabel=field.replace("ten_", "10 "), ylim=(0,None))
    ax.grid(alpha=.25)
    ax.legend(fontsize=8)
fig.suptitle("B4-70 open-water coefficients at pitch ratio 1.0")
fig.savefig(root / "results/b4_70_comparison.png", dpi=160)
