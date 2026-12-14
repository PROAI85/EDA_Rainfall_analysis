"""
Generates a complete Power BI Project (.pbip) for Rainfall Variation Analysis:
- Rainfall_Variation_Analysis.pbip
- Rainfall_Variation_Analysis.SemanticModel/ (definition.pbism + model.bim)
- Rainfall_Variation_Analysis.Report/ (definition.pbir + report.json)
"""

import json
import uuid
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PBIP_DIR = BASE_DIR / "pbip"
SM_DIR = PBIP_DIR / "Rainfall_Variation_Analysis.SemanticModel"
RPT_DIR = PBIP_DIR / "Rainfall_Variation_Analysis.Report"

SM_DIR.mkdir(parents=True, exist_ok=True)
RPT_DIR.mkdir(parents=True, exist_ok=True)

RS_CLEANED_PATH = str((DATA_DIR / "rs_cleaned.csv").resolve())
REG_PATH = str((DATA_DIR / "daily_regression_and_forecast.csv").resolve())


def uid() -> str:
    return uuid.uuid4().hex[:20]


def make_column_ref(entity: str, prop: str, alias: str) -> dict:
    return {
        "Column": {
            "Expression": {"SourceRef": {"Source": alias}},
            "Property": prop,
        },
        "Name": f"{entity}.{prop}",
        "NativeReferenceName": prop,
    }


def make_measure_ref(entity: str, prop: str, alias: str) -> dict:
    return {
        "Measure": {
            "Expression": {"SourceRef": {"Source": alias}},
            "Property": prop,
        },
        "Name": f"{entity}.{prop}",
        "NativeReferenceName": prop,
    }


def make_visual(
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    visual_type: str,
    projections: dict,
    entities: list,
    selects: list,
    title: str = "",
    objects: dict | None = None,
) -> dict:
    single_visual = {
        "visualType": visual_type,
        "projections": projections,
        "prototypeQuery": {
            "Version": 2,
            "From": [{"Name": alias, "Entity": ent, "Type": 0} for alias, ent in entities],
            "Select": selects,
        },
        "drillFilterOtherVisuals": True,
    }
    if objects:
        single_visual["objects"] = objects
    if title:
        single_visual.setdefault("vcObjects", {})["title"] = [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "text": {"expr": {"Literal": {"Value": f"'{title}'"}}},
                    "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#0F2C59'"}}}}},
                }
            }
        ]
    single_visual.setdefault("vcObjects", {})["border"] = [
        {
            "properties": {
                "show": {"expr": {"Literal": {"Value": "true"}}},
                "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#8C96A4'"}}}}},
                "radius": {"expr": {"Literal": {"Value": "6D"}}},
            }
        }
    ]
    single_visual["vcObjects"]["background"] = [
        {
            "properties": {
                "show": {"expr": {"Literal": {"Value": "true"}}},
                "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
            }
        }
    ]

    cfg = {
        "name": uid(),
        "layouts": [
            {
                "id": 0,
                "position": {
                    "x": x,
                    "y": y,
                    "z": z,
                    "width": w,
                    "height": h,
                    "tabOrder": z,
                },
            }
        ],
        "singleVisual": single_visual,
    }
    return {
        "x": x,
        "y": y,
        "z": z,
        "width": w,
        "height": h,
        "config": json.dumps(cfg),
        "filters": "[]",
    }


def make_textbox(x: float, y: float, w: float, h: float, z: int, text: str, bg: str = "#2563EB", fg: str = "#FFFFFF", font_size: str = "20px") -> dict:
    cfg = {
        "name": uid(),
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}}],
        "singleVisual": {
            "visualType": "textbox",
            "drillFilterOtherVisuals": True,
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": text,
                                            "textStyle": {
                                                "fontWeight": "bold",
                                                "fontSize": font_size,
                                                "color": fg,
                                            },
                                        }
                                    ],
                                    "horizontalTextAlignment": "center",
                                }
                            ]
                        }
                    }
                ]
            },
            "vcObjects": {
                "background": [
                    {
                        "properties": {
                            "show": {"expr": {"Literal": {"Value": "true"}}},
                            "color": {"solid": {"color": {"expr": {"Literal": {"Value": f"'{bg}'"}}}}},
                        }
                    }
                ]
            },
        },
    }
    return {"x": x, "y": y, "z": z, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"}


def build_model_bim() -> dict:
    fact_m = "\n".join(
        [
            "let",
            f'    Source = Csv.Document(File.Contents("{RS_CLEANED_PATH}"),[Delimiter=",", Columns=14, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
            '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
            '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"date", type date}, {"state_code", Int64.Type}, {"state_name", type text}, {"actual", type number}, {"rfs", type number}, {"normal", type number}, {"deviation", type number}, {"year", Int64.Type}, {"month", Int64.Type}, {"month_name", type text}, {"day", Int64.Type}, {"day_index", Int64.Type}, {"observation_type", type text}, {"rainfall_category", type text}})',
            "in",
            '    #"Changed Type"',
        ]
    )

    reg_m = "\n".join(
        [
            "let",
            f'    Source = Csv.Document(File.Contents("{REG_PATH}"),[Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
            '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
            '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"date", type date}, {"states_reported", Int64.Type}, {"total_actual", type number}, {"avg_actual", type number}, {"avg_normal", type number}, {"avg_deviation", type number}, {"positive_states", Int64.Type}, {"day_index", Int64.Type}, {"predicted_avg_actual", type number}, {"record_type", type text}, {"is_forecast", type logical}})',
            "in",
            '    #"Changed Type"',
        ]
    )

    return {
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": [
                {
                    "name": "FactRainfall",
                    "columns": [
                        {"name": "date", "dataType": "dateTime", "sourceColumn": "date", "formatString": "Short Date"},
                        {"name": "state_code", "dataType": "int64", "sourceColumn": "state_code"},
                        {"name": "state_name", "dataType": "string", "sourceColumn": "state_name", "dataCategory": "StateOrProvince"},
                        {"name": "actual", "dataType": "double", "sourceColumn": "actual"},
                        {"name": "rfs", "dataType": "double", "sourceColumn": "rfs"},
                        {"name": "normal", "dataType": "double", "sourceColumn": "normal"},
                        {"name": "deviation", "dataType": "double", "sourceColumn": "deviation"},
                        {"name": "year", "dataType": "int64", "sourceColumn": "year"},
                        {"name": "month", "dataType": "int64", "sourceColumn": "month"},
                        {"name": "month_name", "dataType": "string", "sourceColumn": "month_name"},
                        {"name": "day", "dataType": "int64", "sourceColumn": "day"},
                        {"name": "day_index", "dataType": "int64", "sourceColumn": "day_index"},
                        {"name": "observation_type", "dataType": "string", "sourceColumn": "observation_type"},
                        {"name": "rainfall_category", "dataType": "string", "sourceColumn": "rainfall_category"},
                    ],
                    "partitions": [
                        {
                            "name": "FactRainfall",
                            "mode": "import",
                            "source": {"type": "m", "expression": fact_m},
                        }
                    ],
                    "measures": [
                        {"name": "Total Actual Rainfall", "expression": "SUM('FactRainfall'[actual])", "formatString": "0.00"},
                        {"name": "Total Normal Rainfall", "expression": "SUM('FactRainfall'[normal])", "formatString": "0.00"},
                        {"name": "Average Actual Rainfall", "expression": "AVERAGE('FactRainfall'[actual])", "formatString": "0.000"},
                        {"name": "Average Normal Rainfall", "expression": "AVERAGE('FactRainfall'[normal])", "formatString": "0.000"},
                        {"name": "Average Deviation", "expression": "AVERAGE('FactRainfall'[deviation])", "formatString": "0.00"},
                        {"name": "Total States", "expression": "DISTINCTCOUNT('FactRainfall'[state_name])", "formatString": "0"},
                        {"name": "Total Observation Days", "expression": "DISTINCTCOUNT('FactRainfall'[date])", "formatString": "0"},
                        {"name": "Total Observations", "expression": "COUNTROWS('FactRainfall')", "formatString": "#,0"},
                        {"name": "Positive Rainfall Observations", "expression": "CALCULATE(COUNTROWS('FactRainfall'), 'FactRainfall'[actual] > 0)", "formatString": "#,0"},
                        {"name": "Zero Rainfall Observations", "expression": "CALCULATE(COUNTROWS('FactRainfall'), 'FactRainfall'[actual] = 0)", "formatString": "#,0"},
                        {"name": "Rainfall Deficit Count", "expression": "CALCULATE(COUNTROWS('FactRainfall'), 'FactRainfall'[rainfall_category] = \"Deficit\")", "formatString": "#,0"},
                        {"name": "Rainfall Excess Count", "expression": "CALCULATE(COUNTROWS('FactRainfall'), 'FactRainfall'[rainfall_category] = \"Excess\")", "formatString": "#,0"},
                        {"name": "Rainfall Adjustment Value", "expression": "SELECTEDVALUE('Rainfall Adjustment %'[Rainfall Adjustment %], 0)", "formatString": "0"},
                        {"name": "Adjusted Rainfall", "expression": "[Total Actual Rainfall] * (1 + DIVIDE([Rainfall Adjustment Value], 100, 0))", "formatString": "0.00"},
                        {"name": "Rainfall Difference", "expression": "[Adjusted Rainfall] - [Total Actual Rainfall]", "formatString": "+0.00;-0.00;0.00"},
                    ],
                },
                {
                    "name": "DailyRegressionForecast",
                    "columns": [
                        {"name": "date", "dataType": "dateTime", "sourceColumn": "date", "formatString": "Short Date"},
                        {"name": "states_reported", "dataType": "int64", "sourceColumn": "states_reported"},
                        {"name": "total_actual", "dataType": "double", "sourceColumn": "total_actual"},
                        {"name": "avg_actual", "dataType": "double", "sourceColumn": "avg_actual"},
                        {"name": "avg_normal", "dataType": "double", "sourceColumn": "avg_normal"},
                        {"name": "avg_deviation", "dataType": "double", "sourceColumn": "avg_deviation"},
                        {"name": "positive_states", "dataType": "int64", "sourceColumn": "positive_states"},
                        {"name": "day_index", "dataType": "int64", "sourceColumn": "day_index"},
                        {"name": "predicted_avg_actual", "dataType": "double", "sourceColumn": "predicted_avg_actual"},
                        {"name": "record_type", "dataType": "string", "sourceColumn": "record_type"},
                        {"name": "is_forecast", "dataType": "boolean", "sourceColumn": "is_forecast"},
                    ],
                    "partitions": [
                        {
                            "name": "DailyRegressionForecast",
                            "mode": "import",
                            "source": {"type": "m", "expression": reg_m},
                        }
                    ],
                    "measures": [
                        {"name": "Observed Daily Avg Rainfall", "expression": "CALCULATE(AVERAGE('DailyRegressionForecast'[avg_actual]), 'DailyRegressionForecast'[is_forecast] = FALSE())", "formatString": "0.000"},
                        {"name": "Predicted Rainfall Estimate", "expression": "AVERAGE('DailyRegressionForecast'[predicted_avg_actual])", "formatString": "0.000"},
                    ],
                },
                {
                    "name": "Rainfall Adjustment %",
                    "columns": [
                        {"name": "Rainfall Adjustment %", "dataType": "int64", "sourceColumn": "Rainfall Adjustment %"}
                    ],
                    "partitions": [
                        {
                            "name": "Rainfall Adjustment %",
                            "mode": "import",
                            "source": {
                                "type": "m",
                                "expression": 'let\n    Source = #table(type table [#"Rainfall Adjustment %"=Int64.Type], List.Transform({-10..20}, each {_ * 5}))\nin\n    Source',
                            },
                        }
                    ],
                },
            ],
        },
    }


def build_report_json() -> dict:
    # Page 1: Overview (Banner + State Table + Pie Chart + Narrative + Clustered Column)
    p1_visuals = [
        make_textbox(16, 12, 1248, 54, 0, "Rainfall Variation Analysis Dashboard", bg="#2563EB", fg="#FFFFFF", font_size="20px"),
        make_visual(
            16, 80, 390, 270, 1, "tableEx",
            projections={
                "Values": [
                    {"queryRef": "FactRainfall.state_name"},
                    {"queryRef": "FactRainfall.Total Actual Rainfall"},
                    {"queryRef": "FactRainfall.Average Normal Rainfall"},
                ]
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_column_ref("FactRainfall", "state_name", "f"),
                make_measure_ref("FactRainfall", "Total Actual Rainfall", "f"),
                make_measure_ref("FactRainfall", "Average Normal Rainfall", "f"),
            ],
            title="State-Wise Rainfall Summary",
        ),
        make_visual(
            420, 80, 380, 270, 2, "pieChart",
            projections={
                "Category": [{"queryRef": "FactRainfall.rainfall_category", "active": True}],
                "Y": [{"queryRef": "FactRainfall.Total Observations"}],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_column_ref("FactRainfall", "rainfall_category", "f"),
                make_measure_ref("FactRainfall", "Total Observations", "f"),
            ],
            title="Observations by Rainfall Category",
        ),
        make_textbox(
            814, 80, 450, 270, 3,
            "Key Findings (Jan–Feb 2009): Himachal Pradesh recorded the highest total actual rainfall (93.50 mm), followed by Arunachal Pradesh (84.14 mm) and Sikkim (63.15 mm). February recorded 292.02 mm vs 204.07 mm in January. 304 observations recorded positive rainfall while 1,416 were zero-rainfall days.",
            bg="#FFFFFF", fg="#1E293B", font_size="12px",
        ),
        make_visual(
            16, 366, 1248, 336, 4, "clusteredColumnChart",
            projections={
                "Category": [{"queryRef": "FactRainfall.state_name", "active": True}],
                "Series": [{"queryRef": "FactRainfall.month_name", "active": True}],
                "Y": [{"queryRef": "FactRainfall.Total Actual Rainfall"}],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_column_ref("FactRainfall", "state_name", "f"),
                make_column_ref("FactRainfall", "month_name", "f"),
                make_measure_ref("FactRainfall", "Total Actual Rainfall", "f"),
            ],
            title="Sum of Actual Rainfall by State and Month",
        ),
    ]

    # Page 2: State Treemap & Distribution
    p2_visuals = [
        make_visual(
            16, 20, 380, 320, 0, "donutChart",
            projections={
                "Category": [{"queryRef": "FactRainfall.month_name", "active": True}],
                "Y": [{"queryRef": "FactRainfall.Total Actual Rainfall"}],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_column_ref("FactRainfall", "month_name", "f"),
                make_measure_ref("FactRainfall", "Total Actual Rainfall", "f"),
            ],
            title="Sum of Actual Rainfall by Month",
        ),
        make_visual(
            16, 356, 380, 344, 1, "clusteredBarChart",
            projections={
                "Category": [{"queryRef": "FactRainfall.observation_type", "active": True}],
                "Y": [{"queryRef": "FactRainfall.Total Observations"}],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_column_ref("FactRainfall", "observation_type", "f"),
                make_measure_ref("FactRainfall", "Total Observations", "f"),
            ],
            title="Zero vs Positive Rainfall Observations",
        ),
        make_visual(
            412, 20, 852, 680, 2, "treemap",
            projections={
                "Group": [{"queryRef": "FactRainfall.state_name", "active": True}],
                "Values": [{"queryRef": "FactRainfall.Total Actual Rainfall"}],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_column_ref("FactRainfall", "state_name", "f"),
                make_measure_ref("FactRainfall", "Total Actual Rainfall", "f"),
            ],
            title="Sum of Actual Rainfall by State (Treemap)",
        ),
    ]

    # Page 3: KPI & Trend + What-If
    p3_visuals = [
        make_visual(
            16, 20, 404, 210, 0, "kpi",
            projections={
                "Indicator": [{"queryRef": "FactRainfall.Total Actual Rainfall"}],
                "TrendLine": [{"queryRef": "FactRainfall.date", "active": True}],
                "Goal": [{"queryRef": "FactRainfall.Total Normal Rainfall"}],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_measure_ref("FactRainfall", "Total Actual Rainfall", "f"),
                make_column_ref("FactRainfall", "date", "f"),
                make_measure_ref("FactRainfall", "Total Normal Rainfall", "f"),
            ],
            title="Total Actual vs Normal Rainfall (mm)",
        ),
        make_visual(
            438, 20, 404, 210, 1, "kpi",
            projections={
                "Indicator": [{"queryRef": "FactRainfall.Average Actual Rainfall"}],
                "TrendLine": [{"queryRef": "FactRainfall.date", "active": True}],
                "Goal": [{"queryRef": "FactRainfall.Average Normal Rainfall"}],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_measure_ref("FactRainfall", "Average Actual Rainfall", "f"),
                make_column_ref("FactRainfall", "date", "f"),
                make_measure_ref("FactRainfall", "Average Normal Rainfall", "f"),
            ],
            title="Average Actual vs Normal Rainfall (mm)",
        ),
        make_visual(
            860, 20, 404, 210, 2, "slicer",
            projections={
                "Values": [{"queryRef": "Rainfall Adjustment %.Rainfall Adjustment %", "active": True}],
            },
            entities=[("w", "Rainfall Adjustment %")],
            selects=[
                make_column_ref("Rainfall Adjustment %", "Rainfall Adjustment %", "w"),
            ],
            title="What-If Rainfall Adjustment (%)",
        ),
        make_visual(
            16, 248, 720, 452, 3, "lineChart",
            projections={
                "Category": [{"queryRef": "DailyRegressionForecast.date", "active": True}],
                "Y": [
                    {"queryRef": "DailyRegressionForecast.Observed Daily Avg Rainfall"},
                    {"queryRef": "DailyRegressionForecast.Predicted Rainfall Estimate"},
                ],
            },
            entities=[("r", "DailyRegressionForecast")],
            selects=[
                make_column_ref("DailyRegressionForecast", "date", "r"),
                make_measure_ref("DailyRegressionForecast", "Observed Daily Avg Rainfall", "r"),
                make_measure_ref("DailyRegressionForecast", "Predicted Rainfall Estimate", "r"),
            ],
            title="Daily Avg Rainfall: Linear Regression & 14-Day Estimate",
        ),
        make_visual(
            752, 248, 512, 452, 4, "clusteredColumnChart",
            projections={
                "Category": [{"queryRef": "FactRainfall.state_name", "active": True}],
                "Y": [
                    {"queryRef": "FactRainfall.Total Actual Rainfall"},
                    {"queryRef": "FactRainfall.Adjusted Rainfall"},
                ],
            },
            entities=[("f", "FactRainfall")],
            selects=[
                make_column_ref("FactRainfall", "state_name", "f"),
                make_measure_ref("FactRainfall", "Total Actual Rainfall", "f"),
                make_measure_ref("FactRainfall", "Adjusted Rainfall", "f"),
            ],
            title="Original vs What-If Adjusted Rainfall by State",
        ),
    ]

    return {
        "config": json.dumps(
            {
                "version": "5.59",
                "themeCollection": {"baseTheme": {"name": "CY24SU10", "version": "5.59", "type": 2}},
                "activeSectionIndex": 0,
                "defaultDrillFilterOtherVisuals": True,
                "settings": {
                    "useNewFilterPaneExperience": True,
                    "allowChangeFilterTypes": True,
                    "useStylableVisualContainerHeader": True,
                },
            }
        ),
        "layoutOptimization": 0,
        "sections": [
            {
                "name": "ReportSectionOverview",
                "displayName": "Overview",
                "width": 1280,
                "height": 720,
                "displayOption": 1,
                "ordinal": 0,
                "visualContainers": p1_visuals,
                "filters": "[]",
            },
            {
                "name": "ReportSectionTreemap",
                "displayName": "State Treemap",
                "width": 1280,
                "height": 720,
                "displayOption": 1,
                "ordinal": 1,
                "visualContainers": p2_visuals,
                "filters": "[]",
            },
            {
                "name": "ReportSectionTrend",
                "displayName": "KPI & Trend",
                "width": 1280,
                "height": 720,
                "displayOption": 1,
                "ordinal": 2,
                "visualContainers": p3_visuals,
                "filters": "[]",
            },
        ],
    }


def main() -> None:
    pbip_file = PBIP_DIR / "Rainfall_Variation_Analysis.pbip"
    pbip_file.write_text(
        json.dumps(
            {
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
                "version": "1.0",
                "artifacts": [{"report": {"path": "Rainfall_Variation_Analysis.Report"}}],
                "settings": {"enableAutoRecovery": True},
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    (SM_DIR / "definition.pbism").write_text(
        json.dumps(
            {
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                "version": "4.0",
                "settings": {},
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    (SM_DIR / "model.bim").write_text(json.dumps(build_model_bim(), indent=2), encoding="utf-8")

    (RPT_DIR / "definition.pbir").write_text(
        json.dumps(
            {
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
                "version": "4.0",
                "datasetReference": {
                    "byPath": {"path": "../Rainfall_Variation_Analysis.SemanticModel"},
                    "byConnection": None,
                },
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    (RPT_DIR / "report.json").write_text(json.dumps(build_report_json(), indent=2), encoding="utf-8")

    print("Created Power BI Project (.pbip) at:", pbip_file)


if __name__ == "__main__":
    main()
