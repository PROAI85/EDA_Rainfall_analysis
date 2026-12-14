# Rainfall Variation Analysis Across Indian States Using Exploratory Data Analysis and Interactive Dashboards

**Course:** Exploratory Data Analysis (`26AM3AEEDA`) — B.E. in Artificial Intelligence and Machine Learning (B.M.S. College of Engineering)  
**Dataset:** `rs.csv` (1,720 records | 32 Indian States/UTs | 1 January 2009 – 27 February 2009)

---

## Project Structure

```text
rainfall-variation-analysis/
├── data/
│   ├── rs_cleaned.csv                    # Cleaned dataset (index removed, ISO dates, derived categories)
│   ├── state_summary.csv                 # State-level aggregated metrics + geographic coordinates
│   ├── daily_regression_and_forecast.csv # Daily averages, OLS predictions & 14-day forecast estimates
│   └── eda_metrics.json                  # Exact computed KPIs, regression metrics & analytical insights
├── notebooks/
│   ├── create_eda_notebook.py            # Reproducible notebook builder
│   └── Rainfall_Variation_Analysis_EDA.ipynb # Executed EDA & regression notebook with outputs
├── powerbi/
│   ├── PowerQuery_Transformations.m      # Power Query (M) cleaning & category logic
│   ├── DAX_Measures.dax                  # All DAX measures, What-If & regression metrics
│   ├── Rainfall_Theme.json               # Blue / White / Light-Grey Power BI JSON theme
│   └── PowerBI_Build_Guide.md            # Complete step-by-step Power BI Desktop build & refresh guide
├── dashboard/
│   ├── index.html                        # Interactive 3-page web dashboard (offline-ready)
│   ├── styles.css                        # Blue, white & light-grey responsive theme
│   ├── app.js                            # Cross-filtering, India map, drill-down, regression & What-If
│   └── data.js                           # Verified preprocessed data bundle
├── screenshots/
│   ├── page1_overview.png                # Page 1: Rainfall Overview Dashboard snapshot
│   ├── page2_geographical.png            # Page 2: Geographical Rainfall Analysis snapshot
│   └── page3_predictive_whatif.png       # Page 3: Predictive Analytics & What-If snapshot
├── preprocess_and_eda.py                 # Main data validation, cleaning & OLS modeling script
├── generate_screenshots.py               # High-res 16:9 snapshot generator
└── README.md
```

---

## Quick Start

1. **Re-run Preprocessing, EDA & Regression:**
   ```powershell
   python preprocess_and_eda.py
   ```
2. **Open the Interactive 3-Page Dashboard:**
   - Open `dashboard/index.html` directly in Chrome/Edge, **or** serve locally:
     ```powershell
     python -m http.server 8765 --directory dashboard
     ```
     and visit `http://localhost:8765`.
3. **Build in Power BI Desktop:**
   - Follow [`powerbi/PowerBI_Build_Guide.md`](./powerbi/PowerBI_Build_Guide.md) using [`PowerQuery_Transformations.m`](./powerbi/PowerQuery_Transformations.m), [`DAX_Measures.dax`](./powerbi/DAX_Measures.dax), and [`Rainfall_Theme.json`](./powerbi/Rainfall_Theme.json).

---

## Verified Analytical Insights (`rs.csv`, Jan–Feb 2009)

- **Data Integrity:** `1,720` observations across `32` Indian states/UTs over `58` observation days (`2009-01-01` to `2009-02-27`), with `0` missing values and `0` duplicate rows. All `1,416` valid zero-rainfall observations (`82.3%`) are preserved; `304` observations (`17.7%`) recorded positive rainfall.
- **Overall Totals & Averages:** Total actual rainfall = **`496.09 mm`**, average actual = **`0.2884 mm`**, average normal = **`0.9051 mm`**, average deviation = **`-63.33%`**.
- **Highest Average Actual Rainfall State:** **Himachal Pradesh** (`1.6404 mm/day`, total `93.50 mm` across 57 observations), followed by **Arunachal Pradesh** (`1.4761 mm/day`, `84.14 mm`) and **Sikkim** (`1.1079 mm/day`, `63.15 mm`).
- **Lowest Average Actual Rainfall States (Tied at 0.00 mm):** **Jammu And Kashmir**, **Tripura**, **Gujarat**, and **Goa** all recorded `0.00 mm` total actual rainfall during their observed Jan–Feb 2009 entries.
- **Highest Individual Observation:** **Sikkim** on **2009-02-25** recorded **`25.08 mm`** actual rainfall (normal `5.10 mm`, deviation **`+391.76%`**, Excess).
- **Project-Defined Deviation Categories** (`Deficit < -19%`, `Near Normal -19% to +19%`, `Excess > +19%`):
  - **Observation level:** `1,600` Deficit (`93.0%`), `23` Near Normal (`1.3%`), `97` Excess (`5.6%`).
  - **State-mean level:** `27` states fall in **Deficit** on average, `5` states/UTs are **Near Normal** on average (**Punjab** `+15.28%`, **Chandigarh** `+1.69%`, **Rajasthan** `-12.30%`, **Assam** `-14.16%`, **Meghalaya** `-15.59%`), and `0` states averaged above `+19%` over the full 58-day window—though `15+` states experienced localized **Excess** rainfall spikes (led by Himachal Pradesh with 10 excess days and Punjab/Arunachal Pradesh with 9 each).
- **Predictive Linear Regression (`Daily Avg Actual ~ Day Index`):**
  - Equation: `y = 0.006198 * DayIndex + 0.107636`
  - Metrics: **`MAE = 0.2922 mm`**, **`RMSE = 0.4324 mm`**, **`R² = 0.0544`**
  - Interpretation: Daily rainfall displays a modest upward drift from January (`avg 0.2185 mm`) into late February (`avg 0.3715 mm`, peaking on `2009-02-11` at `2.1707 mm` and `2009-02-25` at `2.1474 mm`), while the low `R²` reflects episodic, zero-inflated precipitation events rather than a smooth linear trend.
- **Feature Relationships:** `actual` correlates strongly with `rfs` (`r = 0.7083`) and weakly with `normal` (`r = 0.1843`).
