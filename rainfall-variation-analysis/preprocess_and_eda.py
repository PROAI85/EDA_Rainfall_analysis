"""
Rainfall Variation Analysis Across Indian States (Jan-Feb 2009)
Data Preprocessing, Exploratory Data Analysis, and Linear Regression Modeling
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd

RAW_PATH = Path(r"c:\Users\Prajwal\Downloads\rs.csv")
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Real geographic coordinates (approximate state/UT centroids in degrees N, E)
# Used strictly for plotting state positions on the geographical dashboard.
INDIA_STATE_COORDS = {
    "Andhra Pradesh": (15.9129, 79.7400),
    "Arunachal Pradesh": (28.2180, 94.7278),
    "Assam": (26.2006, 92.9376),
    "Bihar": (25.0961, 85.3131),
    "Chandigarh": (30.7333, 76.7794),
    "Chhattisgarh": (21.2787, 81.8661),
    "Delhi": (28.7041, 77.1025),
    "Goa": (15.2993, 74.1240),
    "Gujarat": (22.2587, 71.1924),
    "Haryana": (29.0588, 76.0856),
    "Himachal Pradesh": (31.1048, 77.1734),
    "Jammu And Kashmir": (33.7782, 76.5762),
    "Jharkhand": (23.6102, 85.2799),
    "Karnataka": (15.3173, 75.7139),
    "Kerala": (10.8505, 76.2711),
    "Madhya Pradesh": (22.9734, 78.6569),
    "Maharashtra": (19.7515, 75.7139),
    "Manipur": (24.6637, 93.9063),
    "Meghalaya": (25.4670, 91.3662),
    "Mizoram": (23.1645, 92.9376),
    "Nagaland": (26.1584, 94.5624),
    "Odisha": (20.9517, 85.0985),
    "Puducherry": (11.9416, 79.8083),
    "Punjab": (31.1471, 75.3412),
    "Rajasthan": (27.0238, 74.2179),
    "Sikkim": (27.5330, 88.5122),
    "Tamil Nadu": (11.1271, 78.6569),
    "Telangana": (18.1124, 79.0193),
    "Tripura": (23.9408, 91.9882),
    "Uttar Pradesh": (26.8467, 80.9462),
    "Uttarakhand": (30.0668, 79.0193),
    "West Bengal": (22.9868, 87.8550),
}


def classify_rainfall_deviation(deviation: float) -> str:
    """
    Project-defined visualization categories based on percentage deviation:
    - Deficit: deviation < -19%
    - Near Normal: -19% <= deviation <= +19%
    - Excess: deviation > +19%
    """
    if deviation < -19.0:
        return "Deficit"
    if deviation <= 19.0:
        return "Near Normal"
    return "Excess"


def main() -> None:
    # 1. Load raw dataset
    raw_df = pd.read_csv(RAW_PATH)
    raw_rows = len(raw_df)
    missing_total = int(raw_df.isna().sum().sum())
    exact_duplicates = int(raw_df.duplicated().sum())
    analytical_duplicates = int(raw_df.drop(columns=["index"]).duplicated().sum())

    # 2. Clean & preprocess (remove index from analytical dataset, parse dates, enforce types)
    df = raw_df.drop(columns=["index"]).copy()
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="raise")
    df["state_code"] = df["state_code"].astype(int)
    df["state_name"] = df["state_name"].astype(str).str.strip()
    for col in ["actual", "rfs", "normal", "deviation"]:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(float)

    # Validate state names against coordinate mapping
    unmapped_states = sorted(set(df["state_name"].unique()) - set(INDIA_STATE_COORDS.keys()))
    if unmapped_states:
        raise ValueError(f"Unmapped states found: {unmapped_states}")

    # Preserve zero-rainfall observations and create derived analytical columns
    df = df.sort_values(["date", "state_name"]).reset_index(drop=True)
    min_date = df["date"].min()
    df["year"] = df["date"].dt.year.astype(int)
    df["month"] = df["date"].dt.month.astype(int)
    df["month_name"] = df["date"].dt.month_name()
    df["day"] = df["date"].dt.day.astype(int)
    df["day_index"] = (df["date"] - min_date).dt.days.astype(int) + 1
    df["observation_type"] = np.where(df["actual"] > 0, "Positive Rainfall", "Zero Rainfall")
    df["rainfall_category"] = df["deviation"].apply(classify_rainfall_deviation)

    # Format date cleanly as YYYY-MM-DD for CSV & Power BI
    df_out = df.copy()
    df_out["date"] = df_out["date"].dt.strftime("%Y-%m-%d")
    cleaned_path = DATA_DIR / "rs_cleaned.csv"
    df_out.to_csv(cleaned_path, index=False)

    # 3. State-level summary
    state_summary = (
        df.groupby(["state_code", "state_name"], as_index=False)
        .agg(
            observation_count=("actual", "count"),
            total_actual=("actual", "sum"),
            avg_actual=("actual", "mean"),
            total_normal=("normal", "sum"),
            avg_normal=("normal", "mean"),
            avg_deviation=("deviation", "mean"),
            positive_observations=("actual", lambda s: int((s > 0).sum())),
            zero_observations=("actual", lambda s: int((s == 0).sum())),
            deficit_observations=("rainfall_category", lambda s: int((s == "Deficit").sum())),
            near_normal_observations=("rainfall_category", lambda s: int((s == "Near Normal").sum())),
            excess_observations=("rainfall_category", lambda s: int((s == "Excess").sum())),
            max_actual=("actual", "max"),
        )
    )
    state_summary["state_category"] = state_summary["avg_deviation"].apply(classify_rainfall_deviation)
    state_summary["latitude"] = state_summary["state_name"].map(lambda s: INDIA_STATE_COORDS[s][0])
    state_summary["longitude"] = state_summary["state_name"].map(lambda s: INDIA_STATE_COORDS[s][1])
    state_summary = state_summary.sort_values("avg_actual", ascending=False).reset_index(drop=True)
    state_summary_path = DATA_DIR / "state_summary.csv"
    state_summary.to_csv(state_summary_path, index=False)

    # 4. Daily trend + Linear Regression + 14-day forecast (labeled as estimate)
    daily = (
        df.groupby("date", as_index=False)
        .agg(
            states_reported=("state_name", "count"),
            total_actual=("actual", "sum"),
            avg_actual=("actual", "mean"),
            avg_normal=("normal", "mean"),
            avg_deviation=("deviation", "mean"),
            positive_states=("actual", lambda s: int((s > 0).sum())),
        )
        .sort_values("date")
        .reset_index(drop=True)
    )
    daily["day_index"] = np.arange(1, len(daily) + 1, dtype=int)

    x = daily["day_index"].to_numpy(dtype=float)
    y = daily["avg_actual"].to_numpy(dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    y_pred = slope * x + intercept

    residuals = y - y_pred
    mae = float(np.mean(np.abs(residuals)))
    rmse = float(np.sqrt(np.mean(residuals ** 2)))
    ss_res = float(np.sum(residuals ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = float(1.0 - (ss_res / ss_tot)) if ss_tot > 0 else 0.0

    daily["predicted_avg_actual"] = y_pred
    daily["record_type"] = "Observed"
    daily["is_forecast"] = False

    # 14-day short-horizon forecast (estimates only, clamped at >= 0 for physical interpretability,
    # while also storing raw linear regression value)
    horizon_days = 14
    last_date = daily["date"].max()
    last_idx = int(daily["day_index"].max())
    forecast_rows = []
    for step in range(1, horizon_days + 1):
        f_idx = last_idx + step
        f_date = last_date + pd.Timedelta(days=step)
        f_raw = float(slope * f_idx + intercept)
        forecast_rows.append(
            {
                "date": f_date,
                "states_reported": np.nan,
                "total_actual": np.nan,
                "avg_actual": np.nan,
                "avg_normal": np.nan,
                "avg_deviation": np.nan,
                "positive_states": np.nan,
                "day_index": f_idx,
                "predicted_avg_actual": max(0.0, f_raw),
                "record_type": "Forecast Estimate",
                "is_forecast": True,
            }
        )
    forecast_df = pd.DataFrame(forecast_rows)
    daily_combined = pd.concat([daily, forecast_df], ignore_index=True)
    daily_combined["date"] = pd.to_datetime(daily_combined["date"]).dt.strftime("%Y-%m-%d")
    regression_path = DATA_DIR / "daily_regression_and_forecast.csv"
    daily_combined.to_csv(regression_path, index=False)

    # 5. Summary metrics JSON for verification & dashboard
    max_obs_row = df.loc[df["actual"].idxmax()]
    zero_states = state_summary.loc[state_summary["avg_actual"] == 0, "state_name"].tolist()
    metrics = {
        "data_quality": {
            "raw_rows": raw_rows,
            "cleaned_rows": int(len(df)),
            "missing_values": missing_total,
            "exact_duplicates": exact_duplicates,
            "analytical_duplicates": analytical_duplicates,
            "date_start": min_date.strftime("%Y-%m-%d"),
            "date_end": df["date"].max().strftime("%Y-%m-%d"),
            "observation_days": int(df["date"].nunique()),
            "total_states": int(df["state_name"].nunique()),
        },
        "kpis": {
            "total_actual_rainfall": round(float(df["actual"].sum()), 4),
            "avg_actual_rainfall": round(float(df["actual"].mean()), 4),
            "avg_normal_rainfall": round(float(df["normal"].mean()), 4),
            "avg_deviation_pct": round(float(df["deviation"].mean()), 4),
            "positive_observations": int((df["actual"] > 0).sum()),
            "zero_observations": int((df["actual"] == 0).sum()),
            "deficit_observations": int((df["rainfall_category"] == "Deficit").sum()),
            "near_normal_observations": int((df["rainfall_category"] == "Near Normal").sum()),
            "excess_observations": int((df["rainfall_category"] == "Excess").sum()),
        },
        "regression": {
            "model": "Simple Linear Regression (OLS: Daily Avg Actual ~ Day Index)",
            "slope": round(float(slope), 6),
            "intercept": round(float(intercept), 6),
            "mae": round(mae, 6),
            "rmse": round(rmse, 6),
            "r2": round(r2, 6),
            "forecast_horizon_days": horizon_days,
        },
        "insights": {
            "highest_avg_state": {
                "state_name": str(state_summary.iloc[0]["state_name"]),
                "avg_actual": round(float(state_summary.iloc[0]["avg_actual"]), 4),
                "total_actual": round(float(state_summary.iloc[0]["total_actual"]), 2),
            },
            "lowest_avg_states_tied_zero": zero_states,
            "highest_individual_observation": {
                "date": max_obs_row["date"].strftime("%Y-%m-%d"),
                "state_name": str(max_obs_row["state_name"]),
                "actual": round(float(max_obs_row["actual"]), 2),
                "normal": round(float(max_obs_row["normal"]), 2),
                "deviation": round(float(max_obs_row["deviation"]), 2),
            },
            "corr_actual_rfs": round(float(df["actual"].corr(df["rfs"])), 4),
            "corr_actual_normal": round(float(df["actual"].corr(df["normal"])), 4),
        },
    }
    metrics_path = DATA_DIR / "eda_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("Preprocessing & EDA completed successfully.")
    print(f"Cleaned CSV: {cleaned_path}")
    print(f"State Summary CSV: {state_summary_path}")
    print(f"Regression & Forecast CSV: {regression_path}")
    print(f"Metrics JSON: {metrics_path}")


if __name__ == "__main__":
    main()
