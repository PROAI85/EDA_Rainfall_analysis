// ============================================================================
// Power Query (M) Transformations for Rainfall Variation Analysis (Jan-Feb 2009)
// Query 1: FactRainfall (loads directly from raw rs.csv and performs full cleaning)
// Note: Replace FilePath with your local path to rs.csv before refreshing.
// ============================================================================

let
    FilePath = "C:\Users\Prajwal\Downloads\rs.csv",
    Source = Csv.Document(
        File.Contents(FilePath),
        [Delimiter = ",", Columns = 8, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),

    // Remove unnecessary index column from analytical model
    RemovedIndex = Table.RemoveColumns(PromotedHeaders, {"index"}),

    // Enforce proper date parsing (dd-MM-yyyy) and numerical data types
    ParsedDate = Table.TransformColumns(
        RemovedIndex,
        {{"date", each Date.FromText(_, [Format = "dd-MM-yyyy", Culture = "en-IN"]), type date}}
    ),
    TypedColumns = Table.TransformColumnTypes(
        ParsedDate,
        {
            {"state_code", Int64.Type},
            {"state_name", type text},
            {"actual", type number},
            {"rfs", type number},
            {"normal", type number},
            {"deviation", type number}
        }
    ),

    // Validate and standardize state names; remove duplicates if any appear on refresh
    TrimmedStates = Table.TransformColumns(TypedColumns, {{"state_name", Text.Trim, type text}}),
    RemovedDuplicates = Table.Distinct(TrimmedStates),
    FilteredValidRows = Table.SelectRows(RemovedDuplicates, each [date] <> null and [state_name] <> null),

    // Derived calendar columns (preserving all valid zero-rainfall observations)
    AddedYear = Table.AddColumn(FilteredValidRows, "year", each Date.Year([date]), Int64.Type),
    AddedMonth = Table.AddColumn(AddedYear, "month", each Date.Month([date]), Int64.Type),
    AddedMonthName = Table.AddColumn(AddedMonth, "month_name", each Date.MonthName([date]), type text),
    AddedDay = Table.AddColumn(AddedMonthName, "day", each Date.Day([date]), Int64.Type),
    AddedDayIndex = Table.AddColumn(
        AddedDay,
        "day_index",
        each Duration.Days([date] - #date(2009, 1, 1)) + 1,
        Int64.Type
    ),

    // Observation classification (zero vs positive rainfall)
    AddedObsType = Table.AddColumn(
        AddedDayIndex,
        "observation_type",
        each if [actual] > 0 then "Positive Rainfall" else "Zero Rainfall",
        type text
    ),

    // Project-defined visualization categories based on deviation percentage:
    //   Deficit: deviation < -19%
    //   Near Normal: -19% <= deviation <= +19%
    //   Excess: deviation > +19%
    AddedRainfallCategory = Table.AddColumn(
        AddedObsType,
        "rainfall_category",
        each if [deviation] < -19 then "Deficit"
             else if [deviation] <= 19 then "Near Normal"
             else "Excess",
        type text
    ),
    SortedRows = Table.Sort(AddedRainfallCategory, {{"date", Order.Ascending}, {"state_name", Order.Ascending}})
in
    SortedRows


// ============================================================================
// Query 2: DailyRegressionForecast (loads Python OLS regression & 14-day forecast estimates)
// ============================================================================
/*
let
    ForecastPath = "C:\Users\Prajwal\.gemini\antigravity\scratch\rainfall-variation-analysis\data\daily_regression_and_forecast.csv",
    Source = Csv.Document(File.Contents(ForecastPath), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    TypedColumns = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"date", type date},
            {"states_reported", Int64.Type},
            {"total_actual", type number},
            {"avg_actual", type number},
            {"avg_normal", type number},
            {"avg_deviation", type number},
            {"positive_states", Int64.Type},
            {"day_index", Int64.Type},
            {"predicted_avg_actual", type number},
            {"record_type", type text},
            {"is_forecast", type logical}
        }
    )
in
    TypedColumns
*/
