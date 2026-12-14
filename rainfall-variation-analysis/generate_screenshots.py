"""
Generates high-resolution 16:9 dashboard page screenshots from the verified datasets
for presentation slides and visual documentation.
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SHOT_DIR = BASE_DIR / "screenshots"
SHOT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_DIR / "rs_cleaned.csv", parse_dates=["date"])
state_df = pd.read_csv(DATA_DIR / "state_summary.csv")
reg_df = pd.read_csv(DATA_DIR / "daily_regression_and_forecast.csv", parse_dates=["date"])
metrics = json.loads((DATA_DIR / "eda_metrics.json").read_text(encoding="utf-8"))

NAVY = "#0F2C59"
BLUE = "#2563EB"
LIGHT_BLUE = "#60A5FA"
PALE_BLUE = "#DBEAFE"
SKY = "#0284C7"
GREY = "#94A3B8"
BG = "#F4F6F9"

INDIA_OUTLINE = [
    (23.7, 68.2), (24.8, 70.6), (27.0, 70.2), (29.8, 73.6), (32.4, 74.5),
    (34.5, 73.8), (35.5, 76.2), (34.2, 78.9), (32.3, 78.6), (30.4, 80.2),
    (28.8, 80.2), (27.4, 83.2), (26.7, 87.9), (27.9, 88.8), (26.9, 89.8),
    (27.8, 92.2), (29.3, 95.4), (27.8, 97.2), (25.4, 95.2), (23.6, 93.3),
    (22.0, 92.9), (24.0, 91.2), (25.1, 89.8), (22.3, 89.0), (21.6, 87.3),
    (19.8, 85.8), (17.7, 83.3), (15.8, 80.8), (13.1, 80.3), (10.3, 79.9),
    (8.1, 77.5),  (9.9, 76.2),  (12.8, 74.8), (15.4, 73.8), (19.1, 72.8),
    (21.1, 72.7), (20.7, 70.5), (22.4, 69.0), (23.7, 68.2)
]


def add_header_and_kpis(fig, title, subtitle, kpis):
    fig.patch.set_facecolor(BG)
    fig.text(0.025, 0.955, title, fontsize=18, fontweight="bold", color=NAVY)
    fig.text(0.025, 0.928, subtitle, fontsize=10.5, color="#475569")

    n = len(kpis)
    left = 0.025
    total_w = 0.95
    gap = 0.012
    card_w = (total_w - gap * (n - 1)) / n
    for i, (label, val, sub) in enumerate(kpis):
        x = left + i * (card_w + gap)
        rect = patches.FancyBboxPatch(
            (x, 0.825), card_w, 0.082,
            boxstyle="round,pad=0.004,rounding_size=0.008",
            facecolor="white", edgecolor="#CBD5E1", linewidth=1.0,
            transform=fig.transFigure
        )
        fig.add_artist(rect)
        fig.text(x + 0.01, 0.885, label.upper(), fontsize=8.5, fontweight="bold", color="#64748B")
        fig.text(x + 0.01, 0.850, val, fontsize=14, fontweight="bold", color=NAVY)
        fig.text(x + 0.01, 0.832, sub, fontsize=7.8, color="#64748B")


def style_ax(ax, title):
    ax.set_facecolor("white")
    ax.set_title(title, fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color("#CBD5E1")
    ax.tick_params(colors="#334155", labelsize=8.5)
    ax.grid(alpha=0.22, color="#94A3B8")


def render_page1():
    fig = plt.figure(figsize=(16, 9), dpi=140)
    k = metrics["kpis"]
    dq = metrics["data_quality"]
    add_header_and_kpis(
        fig,
        "Page 1: Rainfall Overview Dashboard (1 Jan - 27 Feb 2009)",
        "Rainfall Variation Analysis Across 32 Indian States/UTs | 1,720 Validated Observations",
        [
            ("Total Actual Rainfall", f"{k['total_actual_rainfall']:.2f} mm", "Cumulative Jan-Feb 2009"),
            ("Avg Actual Rainfall", f"{k['avg_actual_rainfall']:.3f} mm", "Mean per observation"),
            ("Avg Normal Rainfall", f"{k['avg_normal_rainfall']:.3f} mm", "Expected baseline"),
            ("Avg Deviation", f"{k['avg_deviation_pct']:.2f}%", "Mean % vs normal"),
            ("States / UTs", f"{dq['total_states']}", "Distinct Indian regions"),
            ("Observation Days", f"{dq['observation_days']}", "1 Jan - 27 Feb 2009"),
        ],
    )

    gs = fig.add_gridspec(2, 3, left=0.095, right=0.975, top=0.785, bottom=0.075, hspace=0.40, wspace=0.38)

    # 1. Daily trend
    ax1 = fig.add_subplot(gs[0, 0])
    obs_daily = reg_df[~reg_df["is_forecast"]]
    ax1.plot(obs_daily["date"], obs_daily["avg_actual"], color=BLUE, linewidth=1.8, label="Daily Avg Actual")
    ax1.plot(obs_daily["date"], obs_daily["avg_normal"], color=GREY, linestyle="--", linewidth=1.3, label="Daily Avg Normal")
    ax1.fill_between(obs_daily["date"], 0, obs_daily["avg_actual"], color=PALE_BLUE, alpha=0.45)
    style_ax(ax1, "Daily Actual vs Normal Trend")
    ax1.legend(frameon=False, fontsize=8)
    ax1.tick_params(axis="x", rotation=25)
    ax1.set_ylabel("mm", fontsize=8.5)

    # 2. Clustered Actual vs Normal (Top 12)
    ax2 = fig.add_subplot(gs[0, 1])
    top12 = state_df.head(12).iloc[::-1]
    y = np.arange(len(top12))
    ax2.barh(y + 0.18, top12["avg_actual"], height=0.35, color=BLUE, label="Avg Actual")
    ax2.barh(y - 0.18, top12["avg_normal"], height=0.35, color="#CBD5E1", label="Avg Normal")
    ax2.set_yticks(y)
    ax2.set_yticklabels(top12["state_name"], fontsize=7.8)
    style_ax(ax2, "Actual vs Normal by State (Top 12)")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    ax2.set_xlabel("Avg Rainfall (mm)", fontsize=8.5)

    # 3. Top 10 states
    ax3 = fig.add_subplot(gs[0, 2])
    top10 = state_df.head(10).iloc[::-1]
    ax3.barh(top10["state_name"], top10["avg_actual"], color=BLUE, height=0.62)
    style_ax(ax3, "Top 10 States by Avg Actual Rainfall")
    ax3.tick_params(axis="y", labelsize=8)
    ax3.set_xlabel("Avg Actual (mm)", fontsize=8.5)

    # 4. Bottom 10 states
    ax4 = fig.add_subplot(gs[1, 0])
    bot10 = state_df.tail(10)
    ax4.barh(bot10["state_name"], bot10["avg_actual"], color=LIGHT_BLUE, height=0.62)
    style_ax(ax4, "Bottom 10 States (4 Tied at 0.00 mm)")
    ax4.tick_params(axis="y", labelsize=8)
    ax4.set_xlabel("Avg Actual (mm)", fontsize=8.5)

    # 5. Histogram
    ax5 = fig.add_subplot(gs[1, 1])
    ax5.hist(df["actual"], bins=20, color=LIGHT_BLUE, edgecolor=NAVY, alpha=0.9)
    style_ax(ax5, "Actual Rainfall Distribution (n=1,720)")
    ax5.set_xlabel("Actual Rainfall (mm)", fontsize=8.5)
    ax5.set_ylabel("Observations", fontsize=8.5)

    # 6. Donut chart
    ax6 = fig.add_subplot(gs[1, 2])
    ax6.set_facecolor("white")
    counts = [k["zero_observations"], k["positive_observations"]]
    labels = [
        f"Zero Rainfall\n{k['zero_observations']:,} ({k['zero_observations']/1720*100:.1f}%)",
        f"Positive Rainfall\n{k['positive_observations']:,} ({k['positive_observations']/1720*100:.1f}%)",
    ]
    ax6.pie(counts, labels=labels, colors=["#CBD5E1", BLUE], startangle=90,
            wedgeprops={"width": 0.42, "edgecolor": "white"}, textprops={"fontsize": 8.5, "color": NAVY})
    ax6.set_title("Zero vs Positive Rainfall Share", fontsize=11, fontweight="bold", color=NAVY, pad=8)

    fig.savefig(SHOT_DIR / "page1_overview.png", dpi=140)
    plt.close(fig)


def render_page2():
    fig = plt.figure(figsize=(16, 9), dpi=140)
    k = metrics["kpis"]
    add_header_and_kpis(
        fig,
        "Page 2: Geographical Rainfall Analysis Across India",
        "Spatial Distribution, Actual vs Normal Comparison, and Project-Defined Deviation Status",
        [
            ("Highest Avg State", "Himachal Pradesh", "1.640 mm/day (93.50 mm)"),
            ("Peak Observation", "Sikkim (25.08 mm)", "25 Feb 2009 (+391.76%)"),
            ("Zero-Rainfall States", "4 States/UTs", "J&K, Tripura, Gujarat, Goa"),
            ("Deficit Obs (< -19%)", f"{k['deficit_observations']:,}", "93.0% of observations"),
            ("Near Normal Obs", f"{k['near_normal_observations']}", "-19% to +19% band"),
            ("Excess Obs (> +19%)", f"{k['excess_observations']}", "5.6% of observations"),
        ],
    )

    gs = fig.add_gridspec(2, 2, left=0.05, right=0.975, top=0.785, bottom=0.075, hspace=0.38, wspace=0.32, width_ratios=[1.12, 1])

    # India map
    ax_map = fig.add_subplot(gs[:, 0])
    ax_map.set_facecolor("#EFF6FF")
    lons = [p[1] for p in INDIA_OUTLINE]
    lats = [p[0] for p in INDIA_OUTLINE]
    ax_map.fill(lons, lats, facecolor="white", edgecolor="#60A5FA", linewidth=1.6, zorder=1)
    sc = ax_map.scatter(
        state_df["longitude"], state_df["latitude"],
        s=65 + state_df["avg_actual"] * 280,
        c=state_df["avg_actual"],
        cmap="Blues",
        edgecolors=NAVY,
        linewidths=1.0,
        zorder=3,
    )
    label_offsets = {
        "Himachal Pradesh": (0.5, 0.55),
        "Punjab": (-3.6, 0.35),
        "Chandigarh": (-4.6, -0.65),
        "Uttarakhand": (0.65, -0.15),
        "Sikkim": (-0.4, 0.75),
        "Arunachal Pradesh": (-4.8, 0.85),
        "Assam": (-2.4, 0.65),
        "Nagaland": (0.45, -0.55),
        "Puducherry": (0.5, -0.15),
    }
    for _, row in state_df.head(9).iterrows():
        dx, dy = label_offsets.get(row["state_name"], (0.45, 0.15))
        ax_map.text(row["longitude"] + dx, row["latitude"] + dy, row["state_name"], fontsize=7.4, fontweight="bold", color=NAVY, zorder=4)
    ax_map.set_xlim(66.5, 99.5)
    ax_map.set_ylim(6.5, 36.8)
    cb = fig.colorbar(sc, ax=ax_map, fraction=0.036, pad=0.02)
    cb.set_label("Avg Actual Rainfall (mm)", fontsize=8.5, color=NAVY)
    style_ax(ax_map, "India State-Wise Rainfall Intensity Map (32 States/UTs)")
    ax_map.set_xlabel("Longitude (°E)", fontsize=8.5)
    ax_map.set_ylabel("Latitude (°N)", fontsize=8.5)

    # Top/Bottom Deviation %
    ax_dev = fig.add_subplot(gs[0, 1])
    sorted_dev = state_df.sort_values("avg_deviation", ascending=True).tail(16)
    colors = [
        "#DC2626" if c == "Deficit" else ("#64748B" if c == "Near Normal" else SKY)
        for c in sorted_dev["state_category"]
    ]
    ax_dev.barh(sorted_dev["state_name"], sorted_dev["avg_deviation"], color=colors, height=0.65)
    ax_dev.axvline(0, color="#475569", linewidth=0.9)
    ax_dev.axvline(-19, color="#DC2626", linestyle="--", linewidth=0.8, alpha=0.6)
    ax_dev.axvline(19, color=SKY, linestyle="--", linewidth=0.8, alpha=0.6)
    style_ax(ax_dev, "State Average Deviation % (Top 16 by Deviation)")
    ax_dev.tick_params(axis="y", labelsize=7.5)
    ax_dev.set_xlabel("Average Deviation (%)", fontsize=8.5)

    # State Actual vs Normal Scatter
    ax_sc = fig.add_subplot(gs[1, 1])
    ax_sc.scatter(state_df["avg_normal"], state_df["avg_actual"], s=70, color=BLUE, alpha=0.85, edgecolors=NAVY)
    lim = max(state_df["avg_normal"].max(), state_df["avg_actual"].max()) * 1.08
    ax_sc.plot([0, lim], [0, lim], linestyle="--", color=GREY, label="Normal Parity (Actual = Normal)")
    for _, row in state_df.head(5).iterrows():
        ax_sc.text(row["avg_normal"] + 0.05, row["avg_actual"] + 0.04, row["state_name"], fontsize=7.5, color=NAVY)
    style_ax(ax_sc, "State Avg Actual vs Avg Normal Rainfall")
    ax_sc.set_xlabel("Avg Normal Rainfall (mm)", fontsize=8.5)
    ax_sc.set_ylabel("Avg Actual Rainfall (mm)", fontsize=8.5)
    ax_sc.legend(frameon=False, fontsize=8)

    fig.savefig(SHOT_DIR / "page2_geographical.png", dpi=140)
    plt.close(fig)


def render_page3():
    fig = plt.figure(figsize=(16, 9), dpi=140)
    rm = metrics["regression"]
    tot = metrics["kpis"]["total_actual_rainfall"]
    sim_pct = 20
    adj_tot = tot * (1 + sim_pct / 100)
    diff = adj_tot - tot

    add_header_and_kpis(
        fig,
        "Page 3: Predictive Analytics (Linear Regression) & What-If Simulator",
        f"OLS Trend Model (y = {rm['slope']:.4f}x + {rm['intercept']:.4f}) & +20% Scenario Preview",
        [
            ("Regression MAE", f"{rm['mae']:.4f} mm", "Mean Absolute Error"),
            ("Regression RMSE", f"{rm['rmse']:.4f} mm", "Root Mean Squared Error"),
            ("Model R²", f"{rm['r2']:.4f}", "Episodic daily variance"),
            ("Original Total", f"{tot:.2f} mm", "Immutable baseline"),
            ("What-If (+20%)", f"{adj_tot:.2f} mm", "Simulated adjusted total"),
            ("Net Difference", f"+{diff:.2f} mm", "+20% scenario impact"),
        ],
    )

    gs = fig.add_gridspec(2, 1, left=0.05, right=0.97, top=0.785, bottom=0.075, hspace=0.40)

    # Top: Linear Regression + 14-day forecast
    ax1 = fig.add_subplot(gs[0, 0])
    obs = reg_df[~reg_df["is_forecast"]]
    fc = reg_df[reg_df["is_forecast"]]
    ax1.plot(obs["date"], obs["avg_actual"], color=BLUE, marker="o", markersize=3.5, linewidth=1.7, label="Observed Daily Avg Actual")
    ax1.plot(obs["date"], obs["predicted_avg_actual"], color=NAVY, linewidth=2.2, label="Linear Regression Trend (In-Sample)")
    ax1.plot(fc["date"], fc["predicted_avg_actual"], color=SKY, linestyle="--", marker="s", markersize=4, linewidth=2.2, label="14-Day Forecast (ESTIMATE ONLY)")
    ax1.axvspan(obs["date"].max(), fc["date"].max(), color="#E0F2FE", alpha=0.6)
    ax1.axvline(obs["date"].max(), color=SKY, linestyle=":", linewidth=1.3)
    style_ax(ax1, "Daily Average Rainfall Trend & 14-Day Forecast (Forecast = Estimate, Not Actual Observation)")
    ax1.set_ylabel("Rainfall (mm)", fontsize=8.5)
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")

    # Bottom: What-If Comparison (Top 12 States at +20% scenario)
    ax2 = fig.add_subplot(gs[1, 0])
    top12 = state_df.head(12)
    x = np.arange(len(top12))
    w = 0.36
    ax2.bar(x - w / 2, top12["total_actual"], width=w, color=GREY, label="Original Total Rainfall (mm)")
    ax2.bar(x + w / 2, top12["total_actual"] * 1.20, width=w, color=BLUE, label="What-If Adjusted Rainfall (+20% Scenario)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(top12["state_name"], rotation=16, ha="right", fontsize=8.2)
    style_ax(ax2, "What-If Scenario Comparison: Original vs +20% Adjusted Rainfall (Top 12 States)")
    ax2.set_ylabel("Total Rainfall (mm)", fontsize=8.5)
    ax2.legend(frameon=False, fontsize=8.5)

    fig.savefig(SHOT_DIR / "page3_predictive_whatif.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    render_page1()
    render_page2()
    render_page3()
    print("Generated 3 dashboard page screenshots in", SHOT_DIR)
