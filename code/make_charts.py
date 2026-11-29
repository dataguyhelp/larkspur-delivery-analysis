"""Draws the visualization-chapter charts from outputs/deliveries_clean.csv (made by run_steps.py).
1920x1080, DataGuy Classic teal look. Run from this folder: python make_charts.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT, CH = HERE.parent / "outputs", HERE.parent / "charts"
CH.mkdir(exist_ok=True)

BG, PANEL, WHITE, AMBER, MINT, RED, DIM = "#1B3F4C", "#122E38", "#FFFFFF", "#FFC857", "#7FD1C7", "#FF6B6B", "#9DB4BC"
plt.rcParams.update(
    {
        "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
        "text.color": WHITE, "axes.labelcolor": WHITE, "xtick.color": WHITE, "ytick.color": WHITE,
        "axes.edgecolor": DIM, "font.family": "DejaVu Sans", "font.size": 22,
        "axes.spines.top": False, "axes.spines.right": False,
    }
)

df = pd.read_csv(OUT / "deliveries_clean.csv", parse_dates=["ordered_at", "promised_by", "delivered_at", "week"])
done = df[df["status"] != "Cancelled"].copy()
done["late"] = done["late"].astype(bool)


def save(fig, name):
    fig.savefig(CH / name, dpi=100)  # figsize 19.2 x 10.8 gives 1920 x 1080
    plt.close(fig)


# 1. weekly late rate with the launch marked ---------------------------------
w = done.groupby("week")["late"].mean() * 100
fig, ax = plt.subplots(figsize=(19.2, 10.8))
ax.plot(w.index, w.values, color=MINT, lw=5, marker="o", ms=11)
ax.axvline(pd.Timestamp("2026-10-05"), color=AMBER, lw=3, ls="--")
ax.text(pd.Timestamp("2026-10-06"), w.max() + 2.2, "Eastgate zone launches (Oct 5)", color=AMBER, fontsize=24, va="bottom")
ax.set_ylim(0, 25)
ax.set_ylabel("Late deliveries (%)")
ax.set_title("Late rate by week, with the Eastgate launch marked", loc="left", fontsize=36, fontweight="bold", pad=30)
ax.yaxis.grid(True, color=DIM, alpha=0.25)
fig.autofmt_xdate()
fig.subplots_adjust(left=0.07, right=0.97, top=0.88, bottom=0.14)
save(fig, "chart1_weekly_late_rate.png")

# 2. the raw leaderboard (the chart that misleads) ---------------------------
lb = (done.groupby("driver")["late"].mean() * 100).sort_values()
cols = [AMBER if d == "Marco" else MINT for d in lb.index]
fig, ax = plt.subplots(figsize=(19.2, 10.8))
bars = ax.bar(lb.index, lb.values, color=cols, width=0.62)
for b, v in zip(bars, lb.values):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.1f}%", ha="center", fontsize=26, fontweight="bold")
ax.set_ylim(0, 24)
ax.set_ylabel("Late deliveries (%)")
ax.set_title("Late rate by driver, all zones together", loc="left", fontsize=36, fontweight="bold", pad=30)
fig.subplots_adjust(left=0.07, right=0.97, top=0.88, bottom=0.10)
save(fig, "chart2_leaderboard_raw.png")

# 2b. the same chart with a cut-off axis (a real chart mistake) --------------
fig, ax = plt.subplots(figsize=(19.2, 10.8))
ax.bar(lb.index, lb.values, color=cols, width=0.62)
ax.set_ylim(10, 18.5)
ax.set_ylabel("Late deliveries (%)")
ax.set_title("Same numbers, axis starts at 10%", loc="left", fontsize=36, fontweight="bold", pad=30)
fig.subplots_adjust(left=0.07, right=0.97, top=0.88, bottom=0.10)
save(fig, "chart2b_truncated_axis.png")

# 3. Marco vs everyone else, zone by zone ------------------------------------
done["who"] = np.where(done["driver"] == "Marco", "Marco", "Everyone else")
g = done.groupby(["zone", "who"])["late"].agg(rate=lambda s: s.mean() * 100, n="size").reset_index()
order = ["Central", "Riverside", "Hillcrest", "Eastgate"]
x = np.arange(len(order))
fig, ax = plt.subplots(figsize=(19.2, 10.8))
for i, (who, col) in enumerate([("Everyone else", MINT), ("Marco", AMBER)]):
    s = g[g["who"] == who].set_index("zone").loc[order]
    xs = x + (i - 0.5) * 0.38
    ax.bar(xs, s["rate"], width=0.36, color=col, label=who)
    for xx, r, n in zip(xs, s["rate"], s["n"]):
        ax.text(xx, r + 0.8, f"{r:.1f}%", ha="center", fontsize=24, fontweight="bold")
        ax.text(xx, 1.0, f"n={n}", ha="center", fontsize=20, color=BG, fontweight="bold")
ax.set_xticks(x, order)
ax.set_ylim(0, 56)
ax.set_ylabel("Late deliveries (%)")
ax.set_title("Zone by zone: Marco vs everyone else", loc="left", fontsize=36, fontweight="bold", pad=30)
ax.legend(frameon=False, loc="upper left", fontsize=24)
fig.subplots_adjust(left=0.07, right=0.97, top=0.88, bottom=0.10)
save(fig, "chart3_marco_vs_others.png")

# 4. before / after the launch, by zone (dumbbell) -----------------------------
done["period"] = np.where(done["ordered_at"] < "2026-10-05", "before", "after")
p = done.pivot_table(index="zone", columns="period", values="late", aggfunc="mean") * 100
p.loc["All zones"] = done.groupby("period")["late"].mean() * 100
rows = ["All zones", "Central", "Riverside", "Hillcrest", "Eastgate"]
fig, ax = plt.subplots(figsize=(19.2, 10.8))
for i, r in enumerate(rows):
    b, a = p.loc[r, "before"], p.loc[r, "after"]
    if not np.isnan(b):
        ax.plot([b, a], [i, i], color=DIM, lw=5, zorder=1)
        ax.scatter([b], [i], s=420, color=MINT, zorder=2)
        # label each dot on the outer side so the numbers never overlap
        left_is_before = b <= a
        ax.text(b - 0.9 if left_is_before else b + 0.9, i, f"{b:.1f}%", ha="right" if left_is_before else "left", va="center", fontsize=24, color=MINT)
        ax.text(a + 0.9 if left_is_before else a - 0.9, i, f"{a:.1f}%", ha="left" if left_is_before else "right", va="center", fontsize=24, color=AMBER)
        ax.scatter([a], [i], s=420, color=AMBER, zorder=3)
    else:
        ax.scatter([a], [i], s=420, color=AMBER, zorder=3)
        ax.text(a + 0.9, i, f"{a:.1f}%  (new zone)", ha="left", va="center", fontsize=24, color=AMBER)
ax.set_yticks(range(len(rows)), rows)
ax.invert_yaxis()
ax.set_xlim(0, 36)
ax.set_xlabel("Late deliveries (%)")
ax.set_title("Overall late rate rose, but the old zones stayed flat", loc="left", fontsize=36, fontweight="bold", pad=30)
ax.scatter([], [], s=200, color=MINT, label="Sep 1 to Oct 4")
ax.scatter([], [], s=200, color=AMBER, label="Oct 5 to Nov 15")
ax.legend(frameon=False, loc="upper right", fontsize=24)
fig.subplots_adjust(left=0.12, right=0.97, top=0.88, bottom=0.12)
save(fig, "chart4_before_after_by_zone.png")

# numbers behind the charts, saved for the script ------------------------------
(OUT / "chart_numbers.txt").write_text(
    f"weekly late pct, min and max: {w.min():.1f}, {w.max():.1f}\n"
    + "leaderboard:\n" + lb.round(1).to_string() + "\n\n"
    + "marco vs others:\n" + g.round(1).to_string(index=False) + "\n\n"
    + "before/after:\n" + p.round(1).to_string() + "\n",
    encoding="utf-8",
)
print("charts saved:", sorted(f.name for f in CH.glob("*.png")))
