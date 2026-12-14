"""
Generates the B.M.S. College of Engineering AAT-Lab Project Report (.docx)
following the prescribed template structure, alignment, fonts, colors, and page breaks.
"""

import json
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SHOT_DIR = BASE_DIR / "screenshots"
OUT_DIR = BASE_DIR / "report"
OUT_DIR.mkdir(parents=True, exist_ok=True)

METRICS = json.loads((DATA_DIR / "eda_metrics.json").read_text(encoding="utf-8"))

NAVY = RGBColor(0x1F, 0x38, 0x64)
DARK_RED = RGBColor(0xC0, 0x00, 0x00)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
BLACK = RGBColor(0x00, 0x00, 0x00)
MUTED = RGBColor(0x33, 0x33, 0x33)

FONT_NAME = "Cambria"


def set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_run(p, text: str, size: float = 11, bold: bool = False, italic: bool = False, color: RGBColor = BLACK, underline: bool = False):
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.underline = underline
    r.font.color.rgb = color
    return r


def add_centered_line(doc, text: str, size: float = 11, bold: bool = False, italic: bool = False, color: RGBColor = BLACK, space_after: float = 4, space_before: float = 0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    add_run(p, text, size=size, bold=bold, italic=italic, color=color)
    return p


def add_chapter_heading(doc, chapter_label: str, title: str):
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(4)
    p1.paragraph_format.space_after = Pt(2)
    add_run(p1, chapter_label, size=14, bold=True, color=NAVY)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(12)
    add_run(p2, title, size=14, bold=True, color=NAVY)


def add_section_heading(doc, text: str, space_before: float = 10, space_after: float = 4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    add_run(p, text, size=12, bold=True, color=BLACK)
    return p


def add_body_para(doc, text: str, space_after: float = 6, bold: bool = False, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    add_run(p, text, size=11, bold=bold, color=BLACK)
    return p


def add_bullet(doc, lead: str, body: str = ""):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    add_run(p, "• " + lead, size=11, bold=bool(body), color=BLACK)
    if body:
        add_run(p, body, size=11, bold=False, color=BLACK)
    return p


def add_styled_table(doc, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None, header_bg: str = "EEF2F7"):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"

    # Header row
    for j, h in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, header_bg)
        set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_run(p, h, size=10.5, bold=True, color=BLACK)

    # Data rows
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = tbl.rows[i].cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            add_run(p, val, size=10, bold=False, color=BLACK)

    if col_widths:
        for row in tbl.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Inches(w)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)
    return tbl


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rColor = OxmlElement("w:color")
    rColor.set(qn("w:val"), "0070C0")
    rSz = OxmlElement("w:sz")
    rSz.set(qn("w:val"), "20")
    rPr.append(rColor)
    rPr.append(rSz)
    r.append(rPr)
    fldSimple.append(r)
    p._p.append(fldSimple)


def build_report(toc_pages: dict[str, str] | None = None) -> Path:
    if toc_pages is None:
        toc_pages = {
            "ABSTRACT": "2",
            "TOC": "3",
            "CH1": "4",
            "CH2": "5",
            "CH3": "6",
            "CH4": "7",
            "CH5": "11",
            "CH6": "13",
            "APP_A": "14",
        }

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(0.9)
    sec.right_margin = Inches(0.9)
    sec.different_first_page_header_footer = False
    add_page_number_footer(sec)

    # ==================== PAGE 1: COVER PAGE ====================
    add_centered_line(doc, "B.M.S COLLEGE OF ENGINEERING", size=16, bold=True, color=NAVY, space_after=2)
    add_centered_line(doc, "(An Autonomous Institution Affiliated to VTU, Belagavi)", size=11, italic=True, color=BLACK, space_after=4)
    add_centered_line(doc, "Post Box No.: 1908, Bull Temple Road, Bengaluru – 560 019", size=10.5, bold=True, color=BLACK, space_after=8)
    add_centered_line(doc, "DEPARTMENT OF MACHINE LEARNING", size=15, bold=True, color=NAVY, space_after=4)
    add_centered_line(doc, "Academic Year: 2026-2027 (Session: Sep 2026- Jan 2027)", size=10.5, bold=True, color=BLACK, space_after=14)

    add_centered_line(doc, "EXPLORATORY DATA ANALYSIS AND VISUALIZATION", size=14, bold=True, color=DARK_RED, space_after=2)
    add_centered_line(doc, "(26AM3AEEDA)", size=14, bold=True, color=DARK_RED, space_after=10)
    add_centered_line(doc, "ALTERNATIVE ASSESSMENT TOOL (AAT)-LAB", size=12, bold=True, color=BLACK, space_after=10)

    add_centered_line(
        doc,
        "“Rainfall Variation Analysis Across Indian States Using Exploratory Data Analysis and Interactive Dashboards”",
        size=13,
        bold=True,
        italic=True,
        color=GREEN,
        space_after=14,
    )

    add_centered_line(doc, "Submitted by", size=11.5, bold=True, color=BLACK, space_after=6)

    sub_tbl = doc.add_table(rows=4, cols=2)
    sub_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sub_tbl.style = "Table Grid"
    sub_rows = [
        ("Student Name:\n    Team Member 1:\n    Team Member 2:\n    Team Member 3:", "\nPrajwal\n[Team Member 2 Name]\n[Team Member 3 Name]"),
        ("USN:\n    Team Member 1:\n    Team Member 2:\n    Team Member 3:", "\n[1BM24AI___]\n[1BM24AI___]\n[1BM24AI___]"),
        ("Semester & Section:", "[III Sem, Section ___]"),
        ("Student Signature:\n    Team Member 1:\n    Team Member 2:\n    Team Member 3:", ""),
    ]
    for idx, (c1, c2) in enumerate(sub_rows):
        row = sub_tbl.rows[idx]
        row.cells[0].width = Inches(2.2)
        row.cells[1].width = Inches(4.2)
        set_cell_margins(row.cells[0], top=60, bottom=60, left=100, right=100)
        set_cell_margins(row.cells[1], top=60, bottom=60, left=100, right=100)
        p0 = row.cells[0].paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        add_run(p0, c1, size=10.5)
        p1 = row.cells[1].paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        add_run(p1, c2, size=10.5)

    add_centered_line(doc, "Valuation Report (to be Filled by the faculty)", size=10.5, bold=True, color=BLACK, space_before=14, space_after=4)

    val_tbl = doc.add_table(rows=2, cols=4)
    val_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    val_tbl.style = "Table Grid"
    val_tbl.rows[0].cells[1].merge(val_tbl.rows[0].cells[3])
    set_cell_margins(val_tbl.rows[0].cells[0], 60, 60, 100, 100)
    set_cell_margins(val_tbl.rows[0].cells[1], 60, 60, 100, 100)
    add_run(val_tbl.rows[0].cells[0].paragraphs[0], "Faculty In-charge:", size=10.5)
    add_run(val_tbl.rows[0].cells[1].paragraphs[0], "Prof. [Guide Name]", size=11)

    for j, txt in enumerate(["Faculty Signature\nwith date:", "", "Score:", ""]):
        set_cell_margins(val_tbl.rows[1].cells[j], 80, 80, 100, 100)
        add_run(val_tbl.rows[1].cells[j].paragraphs[0], txt, size=10.5)

    widths_val = [1.5, 2.2, 0.8, 1.9]
    for r in val_tbl.rows:
        for j, w in enumerate(widths_val):
            try:
                r.cells[j].width = Inches(w)
            except Exception:
                pass

    # ==================== PAGE 2: ABSTRACT ====================
    doc.add_page_break()
    p_abs = doc.add_paragraph()
    p_abs.paragraph_format.space_after = Pt(10)
    add_run(p_abs, "ABSTRACT", size=14, bold=True, color=NAVY)

    add_body_para(
        doc,
        "Rainfall variability across India directly impacts agriculture, water resource planning, and regional disaster preparedness. "
        "This project presents an end-to-end Exploratory Data Analysis (EDA) and interactive dashboard study on state-wise daily rainfall observations "
        "across 32 Indian states and Union Territories from 1 January 2009 to 27 February 2009 (1,720 validated records from rs.csv). "
        "Using Python (Pandas, NumPy, Matplotlib) and Power Query (M), the dataset was audited for completeness, standardized with ISO dates and derived calendar attributes, "
        "and enriched with project-defined deviation categories (Deficit < -19%, Near Normal -19% to +19%, Excess > +19%) while strictly preserving all 1,416 valid zero-rainfall observations."
    )
    add_body_para(
        doc,
        "Analytical results show a cumulative actual rainfall of 496.09 mm against a normal benchmark of 1,556.72 mm (-68.13% overall), with Himachal Pradesh recording the highest average daily rainfall (1.640 mm/day) "
        "and Sikkim recording the highest single-day observation (25.08 mm on 25 February 2009). An Ordinary Least Squares (OLS) linear regression model evaluated daily average rainfall trends "
        "(MAE = 0.2922 mm, RMSE = 0.4324 mm, R² = 0.0544), highlighting the episodic, zero-inflated nature of winter precipitation. "
        "Finally, a three-page interactive dashboard was developed in Power BI Desktop (.pbip) and an accompanying web preview featuring state-level summaries, a treemap distribution, KPI sparklines, "
        "forecast estimates, and a dynamic What-If percentage adjustment simulator."
    )

    # ==================== PAGE 3: TABLE OF CONTENTS ====================
    doc.add_page_break()
    add_centered_line(doc, "TABLE OF CONTENTS", size=14, bold=True, color=NAVY, space_after=12)

    toc_rows = [
        ["", "ABSTRACT", toc_pages["ABSTRACT"]],
        ["", "TABLE OF CONTENTS", toc_pages["TOC"]],
        ["1", "INTRODUCTION", toc_pages["CH1"]],
        ["1.1", "Problem Statement", ""],
        ["1.2", "Objectives", ""],
        ["2", "DATASET DESCRIPTION AND SOURCE", toc_pages["CH2"]],
        ["2.1", "Dataset Description", ""],
        ["2.2", "Dataset Source", ""],
        ["2.3", "Data Dictionary", ""],
        ["3", "DATA PREPROCESSING", toc_pages["CH3"]],
        ["3.1", "Data Quality Assessment", ""],
        ["3.2", "Preprocessing Methods", ""],
        ["4", "EXPLORATORY DATA ANALYSIS, VISUALIZATION AND RESULTS", toc_pages["CH4"]],
        ["4.1", "Univariate Analysis", ""],
        ["4.2", "Bivariate / Multivariate Analysis", ""],
        ["4.3", "Visualization Techniques", ""],
        ["4.4", "Dashboard Design and Interactivity", ""],
        ["4.5", "Dashboard Screenshots", ""],
        ["4.6", "Key Findings and Insights", ""],
        ["5", "LEARNING OUTCOMES WITH CO-PO-SDG MAPPING", toc_pages["CH5"]],
        ["5.1", "Learning Outcomes", ""],
        ["5.2", "Course Outcomes", ""],
        ["5.3", "CO - POs Mapping", ""],
        ["5.4", "Sustainable Development Goals (SDG) Mapping", ""],
        ["6", "CONCLUSION", toc_pages["CH6"]],
        ["6.1", "Conclusion", ""],
        ["APPENDIX A", "REFERENCES", toc_pages["APP_A"]],
    ]
    toc_tbl = add_styled_table(doc, ["CH. NO.", "TITLE", "PAGE NO."], toc_rows, col_widths=[1.1, 4.4, 0.9], header_bg="FFFFFF")
    for r_idx, row_data in enumerate(toc_rows, start=1):
        if row_data[0] in {"1", "2", "3", "4", "5", "6", "APPENDIX A"}:
            for j in range(3):
                for run in toc_tbl.rows[r_idx].cells[j].paragraphs[0].runs:
                    run.bold = True

    # ==================== CHAPTER 1: INTRODUCTION ====================
    doc.add_page_break()
    add_chapter_heading(doc, "CHAPTER-1", "INTRODUCTION")

    add_section_heading(doc, "1.1 Problem Statement")
    add_body_para(
        doc,
        "India exhibits pronounced spatial and temporal variability in precipitation across its states and Union Territories. Even during the winter months of January and February, "
        "northern Himalayan states receive western disturbance precipitation while peninsular and western regions often experience prolonged dry spells. "
        "Raw meteorological tables alone make it difficult for analysts and decision-makers to identify which states face severe rainfall deficits, "
        "how actual rainfall compares against historical normal benchmarks, and how potential percentage shifts would affect regional totals. "
        "Therefore, there is a need for systematic Exploratory Data Analysis (EDA) paired with an interactive dashboard to quantify state-wise rainfall variation, "
        "evaluate trend predictability, and support scenario-based exploration."
    )

    add_section_heading(doc, "1.2 Objectives")
    objectives = [
        "1. Audit and preprocess the state-wise rainfall dataset (rs.csv) by validating data types, checking for missing or duplicate records, and preserving all valid zero-rainfall observations.",
        "2. Derive calendar features (year, month, day, day index) and classify observations into project-defined deviation categories (Deficit, Near Normal, and Excess).",
        "3. Perform univariate, bivariate, and state-level Exploratory Data Analysis to quantify summary statistics, regional extremes, and feature correlations.",
        "4. Fit a Simple Linear Regression model on daily average actual rainfall, evaluate its error metrics (MAE, RMSE, R²), and generate a clearly labeled 14-day forecast estimate.",
        "5. Design and implement a three-page interactive dashboard in Power BI Desktop (.pbip/.pbix) and a matching web preview featuring cross-filtering, treemap distribution, KPI sparklines, and a What-If adjustment parameter.",
    ]
    for obj in objectives:
        add_body_para(doc, obj, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)

    # ==================== CHAPTER 2: DATASET DESCRIPTION AND SOURCE ====================
    doc.add_page_break()
    add_chapter_heading(doc, "CHAPTER-2", "DATASET DESCRIPTION AND SOURCE")

    add_section_heading(doc, "2.1 Dataset Description")
    add_body_para(
        doc,
        "The dataset (rs.csv) comprises 1,720 daily state-level rainfall observation records spanning 32 Indian states and Union Territories over 58 unique dates from "
        "1 January 2009 to 27 February 2009. The raw file contains 8 attributes capturing the observation date, state identifier, actual recorded rainfall (mm), "
        "rfs indicator, normal expected rainfall (mm), and percentage deviation from normal. Importantly, 1,416 records (82.33%) represent valid zero-rainfall days and 304 records (17.67%) represent positive rainfall events."
    )

    add_section_heading(doc, "2.2 Dataset Source")
    add_body_para(
        doc,
        "The dataset was provided as a structured CSV file (rs.csv) containing state-wise daily rainfall, normal rainfall, and deviation records across India for January–February 2009 "
        "for academic Exploratory Data Analysis under course 26AM3AEEDA (B.M.S. College of Engineering)."
    )

    add_section_heading(doc, "2.3 Data Dictionary")
    dict_rows = [
        ["index", "Integer (Raw)", "Original row index from rs.csv; removed from analytical visuals during preprocessing."],
        ["date", "Date (YYYY-MM-DD)", "Observation date parsed from dd-mm-yyyy (1 Jan 2009 to 27 Feb 2009)."],
        ["state_code", "Integer", "Numeric state/UT code identifying each of the 32 Indian regions."],
        ["state_name", "Text", "Name of the Indian state or Union Territory (32 distinct values)."],
        ["actual", "Float (mm)", "Actual observed rainfall in millimeters (min 0.00, max 25.08)."],
        ["rfs", "Float", "Auxiliary rainfall signal/index metric (correlates r = 0.7083 with actual)."],
        ["normal", "Float (mm)", "Historical normal rainfall benchmark for the date and state (min 0.01, max 8.50)."],
        ["deviation", "Float (%)", "Percentage deviation calculated as ((actual - normal) / normal) * 100."],
        ["year, month, day", "Integer (Derived)", "Calendar components extracted from date for time-based slicing."],
        ["month_name", "Text (Derived)", "Month label (January or February)."],
        ["observation_type", "Text (Derived)", "Zero Rainfall (actual = 0) or Positive Rainfall (actual > 0)."],
        ["rainfall_category", "Text (Derived)", "Project-defined category: Deficit (< -19%), Near Normal (-19% to +19%), Excess (> +19%)."],
    ]
    add_styled_table(doc, ["Attribute / Column", "Data Type", "Description"], dict_rows, col_widths=[1.6, 1.4, 3.4])

    # ==================== CHAPTER 3: DATA PREPROCESSING ====================
    doc.add_page_break()
    add_chapter_heading(doc, "CHAPTER-3", "DATA PREPROCESSING")

    add_body_para(
        doc,
        "Before exploratory modeling and dashboard creation, the raw dataset was audited and cleaned to guarantee structural consistency, accurate date sorting, and zero data distortion."
    )

    add_section_heading(doc, "3.1 Data Quality Assessment")
    qa_rows = [
        ["Missing values", "0 missing values across all 8 columns", "No imputation required; all 1,720 rows retained."],
        ["Duplicate records", "0 exact duplicates; 0 analytical duplicates (excluding index)", "Verified uniqueness by date and state_name."],
        ["Inconsistent values", "32 standardized state/UT names; valid zero-rainfall rows (1,416)", "Trimmed whitespace; preserved all actual = 0.00 observations."],
        ["Outliers", "Max actual = 25.08 mm (Sikkim, 25-02-2009); max deviation = +3516.33%", "Retained as genuine meteorological spikes, not data errors."],
        ["Incorrect data types / formats", "date stored as dd-mm-yyyy text; unnecessary index column present", "Converted date to ISO Date type; removed index from visuals."],
    ]
    add_styled_table(doc, ["Issue checked", "Observation / Count", "Action required"], qa_rows, col_widths=[1.7, 2.3, 2.4])

    add_section_heading(doc, "3.2 Preprocessing Methods")
    add_bullet(doc, "Date Standardization: ", "Parsed dd-mm-yyyy strings into proper Date objects (YYYY-MM-DD) and derived year, month, month_name, day, and sequential day_index (1 to 58).")
    add_bullet(doc, "Schema Enforcement & Column Pruning: ", "Removed the raw index column from analytical tables and enforced integer/decimal types on state_code, actual, rfs, normal, and deviation.")
    add_bullet(doc, "Zero-Rainfall Preservation: ", "Explicitly retained all 1,416 zero-rainfall records and tagged them via observation_type ('Zero Rainfall' vs 'Positive Rainfall') to prevent inflated averages.")
    add_bullet(doc, "Project-Defined Categorization: ", "Classified each observation using deviation thresholds: Deficit (< -19%), Near Normal (-19% to +19%), and Excess (> +19%).")
    add_body_para(
        doc,
        "Tools / libraries used: Python 3.13, Pandas 2.3.2, NumPy 2.3.2, Matplotlib 3.11.2, Power Query (M), DAX, and Microsoft Power BI Desktop.",
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    # ==================== CHAPTER 4: EDA, VISUALIZATION AND RESULTS ====================
    doc.add_page_break()
    add_chapter_heading(doc, "CHAPTER-4", "EXPLORATORY DATA ANALYSIS, VISUALIZATION AND RESULTS")

    add_body_para(
        doc,
        "Statistical summaries, correlation checks, linear trend modeling, and interactive Power BI visuals were used to examine how rainfall varied across states and dates."
    )

    add_section_heading(doc, "4.1 Univariate Analysis")
    uni_rows = [
        ["actual (mm)", "1,720", "0.2884", "1.4973", "0.00", "25.08", "496.09"],
        ["normal (mm)", "1,720", "0.9051", "1.0739", "0.01", "8.50", "1,556.72"],
        ["rfs", "1,720", "0.5543", "2.8384", "0.00", "47.88", "953.37"],
        ["deviation (%)", "1,720", "-63.3280", "208.6494", "-100.00", "3,516.33", "—"],
    ]
    add_styled_table(doc, ["Variable", "Count", "Mean", "Std Dev", "Min", "Max", "Total"], uni_rows, col_widths=[1.1, 0.7, 0.9, 0.95, 0.85, 0.95, 0.95])
    add_body_para(
        doc,
        "The distribution of actual rainfall is strongly right-skewed and zero-inflated: 82.33% (1,416) of observations are 0.00 mm, while the remaining 17.67% (304) drive the entire 496.09 mm cumulative total. "
        "At the observation level, 1,600 records (93.0%) fall in Deficit (< -19%), 23 (1.3%) are Near Normal, and 97 (5.6%) are Excess (> +19%)."
    )

    add_section_heading(doc, "4.2 Bivariate / Multivariate Analysis")
    add_bullet(doc, "Monthly Comparison: ", "February 2009 recorded 292.02 mm (mean 0.3715 mm across 786 observations), outpacing January 2009 which recorded 204.07 mm (mean 0.2185 mm across 934 observations).")
    add_bullet(doc, "Feature Correlations: ", "Actual rainfall shows a strong positive Pearson correlation with rfs (r = 0.7083) and a weak correlation with normal rainfall (r = 0.1843).")
    add_bullet(doc, "Linear Regression & Forecast Estimates: ", "Fitting an OLS regression on daily average actual rainfall vs day_index yields y = 0.006198x + 0.107636 with MAE = 0.2922 mm, RMSE = 0.4324 mm, and R² = 0.0544. The low R² reflects episodic storm peaks (11 Feb: 2.17 mm avg; 25 Feb: 2.15 mm avg) rather than a smooth linear trend.")

    add_section_heading(doc, "4.3 Visualization Techniques")
    viz_rows = [
        ["State totals & normal benchmark", "Conditional Table & Clustered Column Chart", "Compares actual vs normal and Jan vs Feb side by side.", "Himachal Pradesh leads (93.50 mm); Feb > Jan."],
        ["Observation & category shares", "Pie Chart & Donut Chart", "Highlights part-to-whole proportions clearly.", "82.3% zero-rainfall vs 17.7% positive; 58.9% in Feb."],
        ["State-wise spatial share", "Power BI Treemap & India Map", "Displays relative contribution across 32 states/UTs.", "Top 4 states account for >56% of total rainfall."],
        ["Daily trend & scenario impact", "KPI Sparklines, Line Chart & What-If Slider", "Tracks goal gaps, OLS trend, and % simulation.", "Overall -68.13% below normal; +20% yields 595.31 mm."],
    ]
    add_styled_table(doc, ["Question / Variable(s)", "Visualization used", "Reason for selection", "Observation"], viz_rows, col_widths=[1.5, 1.6, 1.7, 1.6])

    # ==================== NEW PAGE: 4.4 & 4.5 DASHBOARD DESIGN & SCREENSHOTS ====================
    doc.add_page_break()
    add_section_heading(doc, "4.4 Dashboard Design and Interactivity", space_before=0)
    add_body_para(
        doc,
        "A three-page interactive dashboard was implemented in Power BI Desktop (.pbip/.pbix) alongside an offline-ready web preview. "
        "Page 1 (Overview) combines a conditional-formatted state summary table, a top-states pie chart, a Smart Narrative summary, and a clustered column chart with State, Month, and Category slicers. "
        "Page 2 (State Treemap / Geographical Analysis) visualizes monthly share via a donut chart, zero vs positive observation counts, and an interactive state treemap. "
        "Page 3 (KPI & Trend) presents KPI sparkline cards comparing actual totals against normal goals, the OLS linear regression trend with a 14-day forecast estimate, and a dynamic What-If parameter slider (-50% to +100%) that simulates adjusted rainfall without altering source data."
    )

    add_section_heading(doc, "4.5 Dashboard Screenshots")
    for idx, (fname, caption) in enumerate([
        ("page1_overview.png", "Figure 1: Page 1 — Overall Rainfall Overview Dashboard (KPIs, Daily Trend, State Rankings, Histogram & Donut)"),
        ("page2_geographical.png", "Figure 2: Page 2 — Geographical Rainfall Analysis Across India (State Intensity Map & Deviation Breakdown)"),
        ("page3_predictive_whatif.png", "Figure 3: Page 3 — Predictive Linear Regression, 14-Day Forecast Estimate & What-If Scenario Simulator"),
    ]):
        img_path = SHOT_DIR / fname
        if img_path.exists():
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(4)
            p_img.paragraph_format.space_after = Pt(2)
            p_img.add_run().add_picture(str(img_path), width=Inches(5.7))
            add_centered_line(doc, caption, size=9.5, italic=True, color=MUTED, space_after=8)

    # ==================== NEW PAGE: 4.6 KEY FINDINGS ====================
    doc.add_page_break()
    add_section_heading(doc, "4.6 Key Findings and Insights", space_before=0)
    findings = [
        ("Highest Average Rainfall State: ", "Himachal Pradesh recorded the highest average actual rainfall at 1.6404 mm/day (93.50 mm total across 57 observations), followed by Arunachal Pradesh (1.4761 mm/day, 84.14 mm) and Sikkim (1.1079 mm/day, 63.15 mm)."),
        ("Lowest Average Rainfall States: ", "Four regions—Jammu And Kashmir (57 obs), Tripura (55 obs), Gujarat (39 obs), and Goa (7 obs)—tied at 0.00 mm average and total actual rainfall during the observed Jan–Feb 2009 window."),
        ("Highest Individual Observation: ", "Sikkim recorded the single highest daily rainfall observation of 25.08 mm on 25 February 2009 (normal 5.10 mm, deviation +391.76%, Excess)."),
        ("Deficit vs Near-Normal Regions: ", "Using project-defined thresholds on state-mean deviations, 27 states averaged in Deficit (< -19%), while 5 regions averaged Near Normal (-19% to +19%): Punjab (+15.28%), Chandigarh (+1.69%), Rajasthan (-12.30%), Assam (-14.16%), and Meghalaya (-15.59%)."),
        ("Localized Excess Events: ", "Although no state averaged above +19% across the entire 58-day window, 97 individual Excess observations occurred—led by Himachal Pradesh (10 days), Punjab (9 days), and Arunachal Pradesh (9 days)."),
        ("Predictive & What-If Insights: ", "The OLS trend shows a slight upward drift (+0.0062 mm/day) from dry early January into late-February peaks, while the What-If simulator demonstrates that a +20% scenario raises cumulative rainfall from 496.09 mm to 595.31 mm (+99.22 mm) without modifying the underlying dataset."),
    ]
    for lead, body in findings:
        add_bullet(doc, lead, body)

    # ==================== CHAPTER 5: LEARNING OUTCOMES WITH CO-PO-SDG MAPPING ====================
    doc.add_page_break()
    add_chapter_heading(doc, "CHAPTER-5", "LEARNING OUTCOMES WITH CO-PO-SDG MAPPING")

    add_section_heading(doc, "5.1 Learning Outcomes")
    add_body_para(doc, "After completing the EDA project, students will be able to:", space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
    for lo in [
        "Identify a real-world problem and formulate suitable analytical objectives.",
        "Locate, describe and assess the quality of a relevant dataset.",
        "Apply data preprocessing techniques to prepare data for analysis.",
        "Perform exploratory analysis using appropriate statistical and visualization techniques.",
        "Develop and interpret dashboards to communicate data-driven insights.",
        "Demonstrate teamwork and communicate analytical findings through technical documentation and presentation.",
    ]:
        add_bullet(doc, lo)

    add_section_heading(doc, "5.2 Course Outcomes:")
    co_rows = [
        ["CO1", "Apply statistical and exploratory techniques for preprocessing the identified/given data to derive meaningful insights."],
        ["CO2", "Analyze interactive visualizations and descriptive summaries for analytical workflows using exploratory data analysis tools."],
        ["CO3", "Design interactive dashboards in teams, perform exploratory data analysis, and communicate findings through presentations and project reports to different stakeholders."],
    ]
    add_styled_table(doc, ["CO", "Course Outcome Description"], co_rows, col_widths=[0.8, 5.6])

    add_section_heading(doc, "5.3 CO - POs: Mapping")
    po_headers = ["", "PO1", "PO2", "PO3", "PO4", "PO5", "PO6", "PO7", "PO8", "PO9", "PO10", "PO11", "PSO1", "PSO2", "PSO3"]
    po_rows = [
        ["WK", "2,4", "3", "5", "", "6", "", "9", "9", "", "", "8", "", "", ""],
        ["CO1", "3", "", "", "", "3", "", "", "", "", "", "", "", "", "2"],
        ["CO2", "", "3", "", "", "3", "", "", "", "", "", "", "", "", "2"],
        ["CO3", "", "", "3", "", "3", "", "", "3", "3", "", "2", "", "", "2"],
    ]
    add_styled_table(doc, po_headers, po_rows, col_widths=[0.55] + [0.42] * 14)

    add_section_heading(doc, "Justification for CO PO Mapping")
    justs = [
        "CO1–PO1 (3): Applies statistical and exploratory data analysis concepts to preprocess rainfall data and derive meaningful insights.",
        "CO1–PO5 (3): Uses modern data preprocessing and exploratory analysis tools (Python, Pandas, Power Query) for effective data preparation.",
        "CO2–PO2 (3): Analyzes meteorological datasets using descriptive summaries and interactive visualizations to identify regional patterns.",
        "CO2–PO5 (3): Utilizes EDA tools and visualization techniques to support systematic analytical workflows.",
        "CO3–PO3 (3): Designs interactive dashboards to explore data and communicate complex analytical patterns.",
        "CO3–PO5 (3): Employs modern dashboard and visualization tools (Power BI Desktop) for data exploration and presentation.",
        "CO3–PO8 (3): Considers diverse stakeholder requirements while developing and communicating interactive data dashboards.",
        "CO3–PO9 (3): Collaborates effectively in teams to execute data exploration, visualization, and dashboard projects.",
        "CO3–PO11 (3): Applies project planning and management practices in executing data analytics and dashboard development activities.",
        "CO1–PSO3 (2): Applies statistical preprocessing and EDA techniques to support data-driven analytical applications.",
        "CO2–PSO3 (2): Uses visualization and descriptive analytics techniques to extract insights from data.",
        "CO3–PSO3 (2): Develops interactive dashboards integrating data exploration and visualization for data-driven applications.",
    ]
    for j in justs:
        add_bullet(doc, j)

    add_section_heading(doc, "5.4 Sustainable Development Goals (SDG) Mapping")
    add_body_para(
        doc,
        "SDG 4: Quality Education — Ensure inclusive and equitable quality education and promote lifelong learning opportunities for all.",
        bold=True,
        space_after=4,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )
    add_body_para(
        doc,
        "Students analyze real-world datasets such as rainfall, climate, healthcare, and sales data using EDA techniques. "
        "They use Python and Power BI to create visualizations and dashboards, identify useful patterns, and develop data-driven insights "
        "to support better decision-making and quality education through practical learning. Additionally, analyzing regional rainfall deficits "
        "connects directly to SDG 13 (Climate Action) awareness."
    )

    # ==================== CHAPTER 6: CONCLUSION ====================
    doc.add_page_break()
    add_chapter_heading(doc, "CHAPTER-6", "CONCLUSION")

    add_section_heading(doc, "6.1 Conclusion")
    add_body_para(
        doc,
        "This project successfully demonstrated a complete Exploratory Data Analysis and interactive visualization workflow on Indian state-wise rainfall data (rs.csv, Jan–Feb 2009). "
        "Through careful preprocessing in Python and Power Query, all 1,720 records across 32 states/UTs were validated with zero missing values or duplicates while preserving 1,416 zero-rainfall observations. "
        "The analysis revealed sharp regional contrasts—from 93.50 mm in Himachal Pradesh and a 25.08 mm peak in Sikkim to completely dry conditions in four states—and showed that winter rainfall is episodic (OLS R² = 0.0544) rather than linear. "
        "The resulting three-page Power BI dashboard and interactive web preview provide an intuitive, presentation-ready interface for exploring state deviations, KPI goals, and What-If percentage scenarios. "
        "As future scope, extending the dataset to multi-year monsoon seasons would enable stronger seasonal forecasting models."
    )

    # ==================== APPENDIX A: REFERENCES ====================
    doc.add_page_break()
    add_chapter_heading(doc, "APPENDIX A", "REFERENCES")

    refs = [
        "1. McKinney, W. (2010). Data Structures for Statistical Computing in Python (Pandas). Proceedings of the 9th Python in Science Conference. https://pandas.pydata.org/",
        "2. Harris, C. R., et al. (2020). Array programming with NumPy. Nature, 585, 357–362. https://numpy.org/",
        "3. Hunter, J. D. (2007). Matplotlib: A 2D Graphics Environment. Computing in Science & Engineering, 9(3), 90–95. https://matplotlib.org/",
        "4. Microsoft Corporation. Power BI Desktop & DAX Reference Documentation. https://learn.microsoft.com/en-us/power-bi/",
        "5. India Meteorological Department (IMD) / State-wise Daily Rainfall Dataset (rs.csv, 1 January 2009 – 27 February 2009).",
    ]
    for ref in refs:
        add_body_para(doc, ref, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT)

    out_docx = OUT_DIR / "Rainfall_Variation_Analysis_Report.docx"
    doc.save(out_docx)
    return out_docx


if __name__ == "__main__":
    p = build_report()
    print("Generated:", p)
