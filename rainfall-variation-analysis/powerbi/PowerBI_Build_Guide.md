# Power BI Desktop Build Guide (Student-Built 3-Page Layout)

This guide matches a clean, authentic 3-page Power BI Desktop layout—structured with standard Power BI visuals (Table, Pie Chart, Smart Narrative, Clustered Column, Donut, Treemap, KPI Sparkline Cards, and a What-If Parameter) so it looks like a genuine college mini-project built in Power BI Desktop.

---

## 1. Load Data in Power BI Desktop

1. Open **Power BI Desktop** → **Home** → **Get Data** → **Text/CSV**.
2. Load:
   - [`rs_cleaned.csv`](../data/rs_cleaned.csv) as **`FactRainfall`**
   - [`daily_regression_and_forecast.csv`](../data/daily_regression_and_forecast.csv) as **`DailyRegressionForecast`**
   *(Or use [`PowerQuery_Transformations.m`](./PowerQuery_Transformations.m) in **Blank Query → Advanced Editor** to transform raw `rs.csv` directly.)*
3. Go to **View → Themes → Browse for themes** and apply [`Rainfall_Theme.json`](./Rainfall_Theme.json).
4. Create the measures from [`DAX_Measures.dax`](./DAX_Measures.dax) (especially `Total Actual Rainfall`, `Average Actual Rainfall`, `Average Normal Rainfall`, `Rainfall Adjustment %`, `Adjusted Rainfall`, `Rainfall Difference`).

---

## 2. Page-by-Page Visual Layout

### Page 1: `Overview`
- **Top Banner:** Insert a **Text box** across the top (`Rainfall Variation Analysis Dashboard`, centered, `20 pt`, Blue fill `#2563EB`, white text).
- **Top Left — Table Visual:**
  - Columns: `FactRainfall[state_name]`, `[Total Actual Rainfall]`, `[Average Normal Rainfall]`.
  - Add conditional background color formatting on `[Total Actual Rainfall]` (red/orange/yellow or light-blue gradient).
- **Top Center — Pie Chart:**
  - Legend: `FactRainfall[state_name]` (Top 4 states + Other, or `FactRainfall[rainfall_category]`).
  - Values: `[Total Actual Rainfall]`.
  - Data labels: Percentage of total.
- **Top Right — Smart Narrative Visual:**
  - Insert **Smart narrative** (`Insert → Smart narrative`) so Power BI auto-generates the 4 key summary bullets (highest state, January vs February totals, top state share, observation count).
- **Bottom (Full Width) — Clustered Column Chart:**
  - X-axis: `FactRainfall[state_name]` (Top 12 by `[Total Actual Rainfall]`)
  - Legend: `FactRainfall[month_name]` (January vs February)
  - Y-axis: `[Total Actual Rainfall]`

---

### Page 2: `State Treemap`
- **Left Top — Donut Chart:**
  - Legend: `FactRainfall[month_name]`
  - Values: `[Total Actual Rainfall]`
  - Center/Detail label: Total `496.09 mm` (`58.86%` Feb, `41.14%` Jan).
- **Left Bottom — Stacked Bar Chart:**
  - Y-axis: `FactRainfall[observation_type]` (`Zero Rainfall`, `Positive Rainfall`)
  - X-axis: `Count of state_name` (Observations).
- **Right (Large) — Treemap Visual:**
  - Category: `FactRainfall[state_name]`
  - Values: `[Total Actual Rainfall]`
  - Turn **Data labels** On so each state tile displays its total mm.

---

### Page 3: `KPI & Trend`
- **Top Row — 3 Power BI KPI Visuals (with Area Trendlines):**
  1. **KPI 1:** Value = `[Total Actual Rainfall]` (`496.09`), Trend axis = `FactRainfall[state_name]`, Target = `SUM('FactRainfall'[normal])` (`1,556.72`).
  2. **KPI 2:** Value = `[Average Actual Rainfall]` (`0.29`), Trend axis = `FactRainfall[date]`, Target = `[Average Normal Rainfall]` (`0.91`).
  3. **KPI 3:** Value = February Actual (`292.02`), Target = January Actual (`204.07`).
- **Bottom Left — Line Chart (Linear Regression & 14-Day Estimate):**
  - X-axis: `DailyRegressionForecast[date]`
  - Y-axis: `[Observed Daily Avg Rainfall]`, `[Predicted Rainfall (Trend & Estimate)]`, `[Forecast Only (Estimate)]`.
- **Bottom Right — What-If Parameter & Comparison:**
  - **Modeling → New parameter → Numeric range** (`Rainfall Adjustment %`, `-50` to `100`, step `5`).
  - Add **Card** visuals for `[Total Actual Rainfall]`, `[Adjusted Rainfall]`, and `[Rainfall Difference]`.
  - Add a **Clustered Column Chart** comparing `[Total Actual Rainfall]` vs `[Adjusted Rainfall]` for the Top 5 states.
