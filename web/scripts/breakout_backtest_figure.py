# Draws web/public/figures/breakout/fig1_backtest.png (run from the repo root).
# Sums the rolling backtest in data/breakout/backtest.csv (WNBA Game Score, 200-minute floor):
# hits among each season's top 10 picks, 2019-2026 (80 picks in all).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

bt = pd.read_csv("data/breakout/backtest.csv")
rows = [
    ("Model", bt["model_hits_in_top10"].sum(), "#257de0"),
    ("Checklist", bt["checklist_hits_in_top10"].sum(), "#257de0"),
    ("Random picks", bt["expected_hits_if_random"].sum(), "#b5b5b5"),
]
fig, ax = plt.subplots(figsize=(7, 2.6), dpi=200)
for i, (label, hits, color) in enumerate(rows[::-1]):
    ax.barh(i, hits, height=0.55, color=color)
    ax.text(hits + 0.12, i, f"{hits:.0f}" if label != "Random picks" else f"{hits:.1f}",
            va="center", fontsize=11, color="#191919")
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=11, color="#191919")
ax.set_xlim(0, 8.5)
ax.set_xlabel("Actual breakouts among 80 picks (top 10 each season, 2019-2026)", fontsize=9, color="#666666")
ax.grid(axis="x", color="#e6e6e6", lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb")
ax.tick_params(colors="#666666", length=0)
fig.tight_layout()
fig.savefig("web/public/figures/breakout/fig1_backtest.png", facecolor="white")
print(rows)
