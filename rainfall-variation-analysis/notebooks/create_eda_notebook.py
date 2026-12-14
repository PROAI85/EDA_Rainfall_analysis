"""Builds and writes the EDA Jupyter Notebook cleanly."""

from pathlib import Path
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

cells.append(
    nbf.v4.new_markdown_cell(
        "# Rainfall Variation Analysis Across Indian States (Jan-Feb 2009)\n"
        "**Course:** Exploratory Data Analysis (26AM3AEEDA) - B.E. Artificial Intelligence and Machine Learning  \n"
        "**Dataset:** `rs.csv` (1,720 records across 32 Indian States/UTs, 1 Jan 2009 to 27 Feb 2009)\n\n"
        "---\n"
        "### Objectives\n"
        "1. Validate data quality (missing values, duplicates, data types, zero-rainfall preservation).\n"
        "2. Perform univariate, bivariate, and state-level Exploratory Data Analysis (EDA).\n"
        "3. Categorize observations using project-defined visualization thresholds (`Deficit < -19%`, `Near Normal -19% to +19%`, `Excess > +19%`).\n"
        "4. Fit a Simple Linear Regression model on daily average actual rainfall, evaluate `MAE`, `RMSE`, and `R²`, and produce a 14-day forecast clearly labeled as **estimates**.\n"
    )
)

cells.append(
    nbf.v4.new_code_cell(
        """from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8

BASE_DIR = Path("..").resolve()
RAW_PATH = Path(r"c:\\Users\\Prajwal\\Downloads\\rs.csv")
CLEAN_PATH = BASE_DIR / "data" / "rs_cleaned.csv"
STATE_PATH = BASE_DIR / "data" / "state_summary.csv"
REG_PATH = BASE_DIR / "data" / "daily_regression_and_forecast.csv"

raw_df = pd.read_csv(RAW_PATH)
df = pd.read_csv(CLEAN_PATH, parse_dates=["date"])
state_df = pd.read_csv(STATE_PATH)
reg_df = pd.read_csv(REG_PATH, parse_dates=["date"])

print(f"Raw shape: {raw_df.shape} | Cleaned shape: {df.shape}")
print(f"Missing values (raw): {raw_df.isna().sum().sum()} | Exact duplicates: {raw_df.duplicated().sum()}")
print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()} ({df['date'].nunique()} days)")
print(f"States/UTs covered: {df['state_name'].nunique()}")
df.head()"""
    )
)

cells.append(
    nbf.v4.new_code_cell(
        """# Summary Statistics & Observation Breakdown
summary_stats = df[["actual", "rfs", "normal", "deviation"]].describe().T
summary_stats["sum"] = df[["actual", "rfs", "normal", "deviation"]].sum()
display(summary_stats.round(4))

print("Observation Type Counts (Zero-rainfall observations preserved):")
display(df["observation_type"].value_counts().to_frame("count"))

print("Project-Defined Rainfall Category Counts (based on deviation %):")
display(df["rainfall_category"].value_counts().to_frame("count"))"""
    )
)

cells.append(
    nbf.v4.new_code_cell(
        """# Monthly & State-Level Extremes
monthly = df.groupby(["year", "month", "month_name"], as_index=False).agg(
    observations=("actual", "count"),
    total_actual=("actual", "sum"),
    avg_actual=("actual", "mean"),
    avg_normal=("normal", "mean"),
    avg_deviation=("deviation", "mean"),
    positive_obs=("actual", lambda s: (s > 0).sum()),
)
display(monthly.round(4))

print("Top 10 States by Average Actual Rainfall:")
display(
    state_df[
        ["state_name", "observation_count", "total_actual", "avg_actual", "avg_normal", "avg_deviation", "positive_observations"]
    ]
    .head(10)
    .round(4)
)

print("Bottom 10 States by Average Actual Rainfall:")
display(
    state_df[
        ["state_name", "observation_count", "total_actual", "avg_actual", "avg_normal", "avg_deviation", "positive_observations"]
    ]
    .tail(10)
    .round(4)
)"""
    )
)

cells.append(
    nbf.v4.new_code_cell(
        """# EDA Visualizations: Distribution, Daily Trend, State Comparison, Zero vs Positive Share
fig, axes = plt.subplots(2, 2, figsize=(14, 9))
fig.patch.set_facecolor("white")

# 1. Daily Average Actual vs Normal Rainfall
obs_daily = reg_df[~reg_df["is_forecast"]]
axes[0, 0].plot(obs_daily["date"], obs_daily["avg_actual"], color="#2563EB", marker="o", markersize=3, linewidth=1.8, label="Daily Avg Actual")
axes[0, 0].plot(obs_daily["date"], obs_daily["avg_normal"], color="#94A3B8", linestyle="--", linewidth=1.5, label="Daily Avg Normal")
axes[0, 0].set_title("Daily Average Actual vs Normal Rainfall", color="#0F2C59", fontweight="bold")
axes[0, 0].set_ylabel("Rainfall (mm)")
axes[0, 0].legend(frameon=False)
axes[0, 0].tick_params(axis="x", rotation=30)
axes[0, 0].grid(alpha=0.25)

# 2. Top 10 States Actual vs Normal
top10 = state_df.head(10).iloc[::-1]
y_pos = np.arange(len(top10))
axes[0, 1].barh(y_pos - 0.18, top10["avg_actual"], height=0.35, color="#3B82F6", label="Avg Actual")
axes[0, 1].barh(y_pos + 0.18, top10["avg_normal"], height=0.35, color="#CBD5E1", label="Avg Normal")
axes[0, 1].set_yticks(y_pos)
axes[0, 1].set_yticklabels(top10["state_name"], fontsize=8.5)
axes[0, 1].set_title("Top 10 States: Avg Actual vs Normal Rainfall", color="#0F2C59", fontweight="bold")
axes[0, 1].set_xlabel("Average Rainfall (mm)")
axes[0, 1].legend(frameon=False)
axes[0, 1].grid(axis="x", alpha=0.25)

# 3. Histogram of Actual Rainfall (including zero-rainfall spike)
axes[1, 0].hist(df["actual"], bins=25, color="#60A5FA", edgecolor="#1E3A8A", alpha=0.9)
axes[1, 0].set_title("Distribution of Actual Rainfall Observations (n=1,720)", color="#0F2C59", fontweight="bold")
axes[1, 0].set_xlabel("Actual Rainfall (mm)")
axes[1, 0].set_ylabel("Frequency")
axes[1, 0].grid(alpha=0.25)

# 4. Donut Chart: Zero vs Positive Observations
obs_counts = df["observation_type"].value_counts()
axes[1, 1].pie(
    obs_counts.values,
    labels=[f"{k}\\n({v:,} | {v/len(df)*100:.1f}%)" for k, v in obs_counts.items()],
    colors=["#E2E8F0", "#2563EB"],
    startangle=90,
    wedgeprops={"width": 0.42, "edgecolor": "white"},
)
axes[1, 1].set_title("Zero vs Positive Rainfall Observations", color="#0F2C59", fontweight="bold")

plt.tight_layout()
plt.show()"""
    )
)

cells.append(
    nbf.v4.new_code_cell(
        """# Linear Regression Modeling & 14-Day Forecast (Estimates Only)
obs_only = reg_df[~reg_df["is_forecast"]].copy()
fc_only = reg_df[reg_df["is_forecast"]].copy()

x = obs_only["day_index"].to_numpy(dtype=float)
y = obs_only["avg_actual"].to_numpy(dtype=float)
slope, intercept = np.polyfit(x, y, 1)
y_hat = slope * x + intercept

mae = np.mean(np.abs(y - y_hat))
rmse = np.sqrt(np.mean((y - y_hat) ** 2))
r2 = 1 - np.sum((y - y_hat) ** 2) / np.sum((y - np.mean(y)) ** 2)

print(f"OLS Equation: Predicted Avg Rainfall = {slope:.6f} * DayIndex + {intercept:.6f}")
print(f"MAE = {mae:.4f} mm | RMSE = {rmse:.4f} mm | R2 = {r2:.4f}")

fig, ax = plt.subplots(figsize=(12, 4.8))
ax.plot(obs_only["date"], obs_only["avg_actual"], color="#2563EB", marker="o", markersize=3.5, linewidth=1.6, label="Observed Daily Avg Actual")
ax.plot(obs_only["date"], obs_only["predicted_avg_actual"], color="#0F2C59", linewidth=2.2, linestyle="-", label="Linear Regression Trend (In-Sample)")
ax.plot(fc_only["date"], fc_only["predicted_avg_actual"], color="#0284C7", linewidth=2.2, linestyle="--", marker="s", markersize=4, label="14-Day Forecast (ESTIMATE ONLY)")
ax.axvline(obs_only["date"].max(), color="#94A3B8", linestyle=":", linewidth=1.3)
ax.set_title("Daily Average Actual Rainfall: Linear Regression & 14-Day Estimate", color="#0F2C59", fontweight="bold")
ax.set_ylabel("Average Rainfall (mm)")
ax.legend(frameon=False)
ax.grid(alpha=0.25)
plt.tight_layout()
plt.show()"""
    )
)

nb["cells"] = cells
nb_path = Path(__file__).resolve().parent / "Rainfall_Variation_Analysis_EDA.ipynb"
nbf.write(nb, nb_path)
print("Notebook written to", nb_path)
