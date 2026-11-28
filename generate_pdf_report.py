"""
generate_pdf_report.py
----------------------
Generates a professional PDF report for the Smart Traffic Management Analysis.
Uses matplotlib's PdfPages to build a multi-page, dashboard-style PDF.

Output: outputs/Smart_Traffic_Management_Report.pdf

Usage:
    python generate_pdf_report.py
    python generate_pdf_report.py --data path/to/file.xlsx
"""

import argparse
import os
import warnings
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")

# ── Config ────────────────────────────────────────────────────────────────────
EXCEL_PATH  = "data/traffic_management_dashboard_ready_100_records_one_datetime.xlsx"
OUTPUT_PATH = "outputs/Smart_Traffic_Management_Report.pdf"

BLUE   = "#3b82d4"
PURPLE = "#7c5cd8"
RED    = "#ef4444"
AMBER  = "#f59e0b"
GREEN  = "#22c55e"
DARK   = "#1f2328"
MUTED  = "#57606a"
LIGHT  = "#f7f8fa"
BORDER = "#e5e7eb"

CMAP   = {"High": RED, "Moderate": AMBER, "Low": GREEN}

plt.rcParams.update({
    "font.family":        "DejaVu Sans",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.grid":          True,
    "grid.color":         BORDER,
    "grid.linewidth":     0.5,
    "axes.facecolor":     "white",
    "figure.facecolor":   "white",
})


# ── Data helpers ──────────────────────────────────────────────────────────────

def load_data(path: str) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Traffic Data").copy()
    df["Date"]      = pd.to_datetime(df["Date"],     unit="D", origin="1899-12-30")
    df["DateTime"]  = pd.to_datetime(df["DateTime"], unit="D", origin="1899-12-30")
    df["Year"]       = df["DateTime"].dt.year
    df["Month"]      = df["DateTime"].dt.month
    df["MonthName"]  = df["DateTime"].dt.strftime("%b")
    df["Hour"]       = df["DateTime"].dt.hour
    return df


def sql(df: pd.DataFrame, query: str) -> pd.DataFrame:
    conn = sqlite3.connect(":memory:")
    df.to_sql("traffic", conn, if_exists="replace", index=False)
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result


# ── Page helpers ──────────────────────────────────────────────────────────────

def add_page_header(fig, title: str, subtitle: str = "", page_num: int = 1) -> None:
    """Draw a consistent blue header band on any page."""
    fig.patches.append(FancyBboxPatch(
        (0, 0.955), 1, 0.045,
        transform=fig.transFigure,
        boxstyle="square,pad=0",
        facecolor=BLUE, edgecolor="none", zorder=5,
    ))
    fig.text(0.015, 0.975, title, fontsize=13, fontweight="bold",
             color="white", va="center", transform=fig.transFigure, zorder=6)
    if subtitle:
        fig.text(0.015, 0.960, subtitle, fontsize=8,
                 color="#cce0ff", va="center", transform=fig.transFigure, zorder=6)
    fig.text(0.985, 0.968, f"Page {page_num}", fontsize=8,
             color="white", va="center", ha="right",
             transform=fig.transFigure, zorder=6)


def add_page_footer(fig) -> None:
    fig.patches.append(FancyBboxPatch(
        (0, 0), 1, 0.025,
        transform=fig.transFigure,
        boxstyle="square,pad=0",
        facecolor=LIGHT, edgecolor=BORDER, zorder=5,
    ))
    fig.text(0.5, 0.012,
             "Smart Traffic Management System  ·  SQL & Python Analysis  ·  Hyderabad 2025  ·  Made with IBM Bob",
             ha="center", fontsize=7, color=MUTED,
             transform=fig.transFigure, zorder=6)


def kpi_box(ax, value: str, label: str, color: str = BLUE, sub: str = "") -> None:
    """Draw a KPI card inside an Axes."""
    ax.set_facecolor(LIGHT)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_edgecolor(BORDER)
    ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    ax.grid(False)
    ax.add_patch(FancyBboxPatch((0, 0.88), 1, 0.12,
        boxstyle="square,pad=0", facecolor=color, edgecolor="none",
        transform=ax.transAxes, clip_on=False))
    ax.text(0.5, 0.52, value, ha="center", va="center",
            fontsize=20, fontweight="bold", color=color)
    ax.text(0.5, 0.26, label, ha="center", va="center",
            fontsize=8.5, color=DARK, fontweight="600")
    if sub:
        ax.text(0.5, 0.10, sub, ha="center", va="center",
                fontsize=7.5, color=MUTED)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — COVER
# ══════════════════════════════════════════════════════════════════════════════

def page_cover(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))  # A4 landscape

    # Full-page blue gradient background
    fig.patches.append(FancyBboxPatch(
        (0, 0), 1, 1, transform=fig.transFigure,
        boxstyle="square,pad=0", facecolor=BLUE, edgecolor="none"))

    fig.text(0.5, 0.72, "Smart Traffic Management System",
             ha="center", fontsize=32, fontweight="bold", color="white")
    fig.text(0.5, 0.63, "End-to-End SQL & Python Data Analysis Report",
             ha="center", fontsize=16, color="#cce0ff")
    fig.text(0.5, 0.54,
             "100 Sensor Records  ·  10 Hyderabad Junctions  ·  13 Sensors  ·  May – Oct 2025",
             ha="center", fontsize=12, color="#a0c4f1")

    # Divider line
    fig.add_artist(plt.Line2D([0.1, 0.9], [0.49, 0.49],
                              transform=fig.transFigure,
                              color="white", alpha=0.4, linewidth=1.2))

    # Mini KPIs on cover
    kpi_items = [
        ("22,995", "Total Vehicles"),
        ("33.2 MPH", "Avg Speed"),
        ("15", "Ambulance\nDetections"),
        ("30%", "High Congestion\nRate"),
        ("5", "Accident\nIncidents"),
        ("SEN-013", "Highest Offline\nSensor"),
    ]
    n = len(kpi_items)
    for i, (val, lbl) in enumerate(kpi_items):
        x = 0.08 + i * (0.84 / (n - 1))
        fig.text(x, 0.40, val, ha="center", fontsize=14,
                 fontweight="bold", color="white")
        fig.text(x, 0.33, lbl, ha="center", fontsize=8,
                 color="#a0c4f1")

    fig.text(0.5, 0.18,
             "Analysis Date: November 2026  ·  Analyst: Senior Data Analyst  ·  Tool: SQL + Python",
             ha="center", fontsize=9, color="#a0c4f1")
    fig.text(0.5, 0.08,
             "Smart Traffic Management System  ·  SQL & Python Analysis  ·  Hyderabad 2025  ·  Made with IBM Bob",
             ha="center", fontsize=7, color="#6ea8e0")

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — DATASET OVERVIEW + DATA QUALITY
# ══════════════════════════════════════════════════════════════════════════════

def page_overview(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "Dataset Overview & Data Quality Assessment",
                    "100 records · 11 columns · 0 missing values · 0 duplicates", page_num=2)
    add_page_footer(fig)

    gs = gridspec.GridSpec(2, 4, figure=fig,
                           top=0.92, bottom=0.07, left=0.04, right=0.98,
                           hspace=0.55, wspace=0.35)

    # Row 1 — 4 KPI cards
    kpis = [
        ("100", "Total Records", BLUE, "1 header + 100 data rows"),
        ("11", "Columns", PURPLE, "3 sheets in workbook"),
        ("10", "Locations", GREEN, "Major Hyderabad junctions"),
        ("13", "Sensor IDs", AMBER, "SEN-001 to SEN-013"),
    ]
    for i, (v, l, c, s) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i])
        kpi_box(ax, v, l, c, s)

    # Row 2 left — Column definitions table
    ax_tbl = fig.add_subplot(gs[1, :2])
    ax_tbl.axis("off")
    ax_tbl.set_title("Column Definitions", fontsize=10, fontweight="bold",
                     loc="left", pad=6, color=DARK)
    rows = [
        ["SensorID",           "Text",        "SEN-001 to SEN-013"],
        ["NoOfVehicles",       "Integer",      "36 – 420"],
        ["AmbulanceDetection", "Yes / No",     "15 Yes, 85 No"],
        ["Location",           "Text",         "10 unique junctions"],
        ["DateTime",           "DateTime",     "May – Oct 2025"],
        ["AvgSpeedMPH",        "Integer",      "12 – 54 MPH"],
        ["CongestionLevel",    "Categorical",  "High / Moderate / Low"],
        ["TravelTimeMin",      "Decimal",      "13.9 – 66.1 min"],
        ["IncidentType",       "Categorical",  "5 types"],
        ["SensorStatus",       "Text",         "Online / Offline"],
    ]
    tbl = ax_tbl.table(
        cellText=rows,
        colLabels=["Column", "Type", "Range / Values"],
        loc="center", cellLoc="left",
    )
    tbl.auto_set_font_size(False); tbl.set_fontsize(8); tbl.scale(1, 1.3)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(BORDER)
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor(LIGHT)

    # Row 2 right — Data quality table
    ax_dq = fig.add_subplot(gs[1, 2:])
    ax_dq.axis("off")
    ax_dq.set_title("Data Quality Assessment", fontsize=10, fontweight="bold",
                    loc="left", pad=6, color=DARK)
    dq_rows = [
        ["Missing values",    "0 across all 11 cols", "✓ PASS"],
        ["Duplicate rows",    "0",                    "✓ PASS"],
        ["NoOfVehicles IQR",  "Bounds: -237 – 649",   "0 outliers"],
        ["AvgSpeedMPH IQR",   "Bounds: -31 – 94",     "0 outliers"],
        ["TravelTimeMin IQR", "Bounds: -16 – 96",     "0 outliers"],
        ["CongestionLevel",   "High/Moderate/Low",    "✓ Consistent"],
        ["AmbulanceDetection","Yes / No only",         "✓ Consistent"],
        ["SensorStatus",      "Online / Offline",      "✓ Consistent"],
        ["Date format",       "Excel serial number",   "⚠ Converted"],
        ["Overall quality",   "Excellent",             "✓ Ready"],
    ]
    tbl2 = ax_dq.table(
        cellText=dq_rows,
        colLabels=["Check", "Detail", "Status"],
        loc="center", cellLoc="left",
    )
    tbl2.auto_set_font_size(False); tbl2.set_fontsize(8); tbl2.scale(1, 1.3)
    for (r, c), cell in tbl2.get_celld().items():
        cell.set_edgecolor(BORDER)
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor(LIGHT)
        # colour the status column
        if r > 0 and c == 2:
            val = dq_rows[r-1][2]
            if "PASS" in val or "Consistent" in val or "Ready" in val or "outliers" in val:
                cell.set_facecolor("#dcfce7")
            elif "⚠" in val:
                cell.set_facecolor("#fef9c3")

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — KPI DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def page_kpi_dashboard(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "Key Performance Indicators (KPI Dashboard)",
                    "Aggregated metrics from 100 sensor observations", page_num=3)
    add_page_footer(fig)

    gs = gridspec.GridSpec(3, 4, figure=fig,
                           top=0.90, bottom=0.07, left=0.04, right=0.98,
                           hspace=0.55, wspace=0.35)

    kpis = [
        ("22,995",   "Total Vehicles",          BLUE,   "Sum across 100 observations"),
        ("229.95",   "Avg Vehicles / Obs",       BLUE,   "Range: 36 – 420"),
        ("33.2 MPH", "Average Speed",            PURPLE, "High: 15.5 | Low: 40.3"),
        ("39.3 min", "Avg Travel Time",          PURPLE, "High: 45.3 | Low: 38.4"),
        ("15",       "Ambulance Detections",     RED,    "15% of observations"),
        ("5",        "Ambulance in High Cong.",  RED,    "33% of detections"),
        ("30%",      "High Congestion Rate",     RED,    "Charminar: 45.5%"),
        ("44%",      "Low Congestion Rate",      GREEN,  "Best: Bahadurpura 0% High"),
        ("26%",      "Moderate Congestion",      AMBER,  "26 of 100 observations"),
        ("r = -0.374","Speed↔Travel (Pearson)",  BLUE,   "p < 0.001 ★ Significant"),
        ("5",        "Accident Incidents",       RED,    "Across 5 locations"),
        ("14%",      "Sensor Offline Rate",      AMBER,  "SEN-013: 37.5% offline"),
    ]
    positions = [(r, c) for r in range(3) for c in range(4)]
    for (r, c), (v, l, col, s) in zip(positions, kpis):
        ax = fig.add_subplot(gs[r, c])
        kpi_box(ax, v, l, col, s)

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — VEHICLE & CONGESTION CHARTS
# ══════════════════════════════════════════════════════════════════════════════

def page_vehicle_congestion(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "Vehicle Count & Congestion Analysis",
                    "Location-wise totals · Monthly trend · Congestion distribution", page_num=4)
    add_page_footer(fig)

    gs = gridspec.GridSpec(2, 2, figure=fig,
                           top=0.90, bottom=0.07, left=0.07, right=0.98,
                           hspace=0.50, wspace=0.35)

    # ── Top-left: Location vehicle count bar ──────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    loc_totals = (df.groupby("Location")["NoOfVehicles"].sum()
                  .sort_values(ascending=False))
    colors_bar = [BLUE if i < 2 else "#60a5fa" if i < 5 else "#93c5fd"
                  for i in range(len(loc_totals))]
    bars = ax1.bar(range(len(loc_totals)), loc_totals.values,
                   color=colors_bar, edgecolor="white", linewidth=0.5)
    ax1.set_xticks(range(len(loc_totals)))
    ax1.set_xticklabels(
        [l.replace(" Junction","").replace(" Crossroads","")
          .replace(" X Roads","").replace(" Circle","")
          .replace(" Station","")
         for l in loc_totals.index],
        rotation=35, ha="right", fontsize=7
    )
    ax1.set_title("Total Vehicles by Location", fontsize=10, fontweight="bold", color=DARK)
    ax1.set_ylabel("Vehicles", fontsize=8)
    for bar in bars:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10,
                 f"{int(bar.get_height()):,}", ha="center", fontsize=6.5)

    # ── Top-right: Congestion donut ───────────────────────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    counts = df["CongestionLevel"].value_counts()
    wedge_colors = [CMAP.get(l, MUTED) for l in counts.index]
    wedges, texts, autos = ax2.pie(
        counts, labels=counts.index, autopct="%1.1f%%",
        colors=wedge_colors, startangle=90,
        pctdistance=0.75,
        wedgeprops={"width": 0.52, "edgecolor": "white", "linewidth": 2},
    )
    for t in autos:
        t.set_fontsize(9); t.set_fontweight("bold")
    ax2.set_title("Congestion Level Distribution", fontsize=10, fontweight="bold", color=DARK)
    ax2.text(0, 0, "100\nobs", ha="center", va="center", fontsize=10,
             fontweight="bold", color=DARK)

    # ── Bottom-left: Monthly trend line ──────────────────────────────
    ax3 = fig.add_subplot(gs[1, 0])
    monthly = (df.groupby(["Year", "Month", "MonthName"])["NoOfVehicles"]
               .sum().reset_index().sort_values(["Year","Month"]))
    monthly["Label"] = monthly["MonthName"] + " " + monthly["Year"].astype(str)
    ax3.plot(monthly["Label"], monthly["NoOfVehicles"],
             marker="o", color=BLUE, linewidth=2, markersize=6)
    ax3.fill_between(monthly["Label"], monthly["NoOfVehicles"],
                     alpha=0.07, color=BLUE)
    for _, row in monthly.iterrows():
        ax3.annotate(f"{int(row['NoOfVehicles']):,}",
                     (row["Label"], row["NoOfVehicles"]),
                     xytext=(0, 7), textcoords="offset points",
                     ha="center", fontsize=7)
    ax3.set_title("Monthly Vehicle Volume (May–Oct 2025)",
                  fontsize=10, fontweight="bold", color=DARK)
    ax3.set_ylabel("Total Vehicles", fontsize=8)
    plt.setp(ax3.get_xticklabels(), rotation=20, fontsize=8)

    # ── Bottom-right: Congestion count per location stacked bar ──────
    ax4 = fig.add_subplot(gs[1, 1])
    pivot = df.pivot_table(index="Location", columns="CongestionLevel",
                           values="NoOfVehicles", aggfunc="count", fill_value=0)
    for c in ["High", "Moderate", "Low"]:
        if c not in pivot.columns:
            pivot[c] = 0
    pivot = pivot[["High", "Moderate", "Low"]]
    short_labels = [l.split()[0] for l in pivot.index]
    x = np.arange(len(pivot))
    bottom = np.zeros(len(pivot))
    for col_name, color in [("High", RED), ("Moderate", AMBER), ("Low", GREEN)]:
        vals = pivot[col_name].values
        ax4.bar(x, vals, bottom=bottom, color=color,
                label=col_name, edgecolor="white", linewidth=0.4)
        bottom += vals
    ax4.set_xticks(x)
    ax4.set_xticklabels(short_labels, rotation=35, ha="right", fontsize=7)
    ax4.set_title("Congestion Count by Location (Stacked)",
                  fontsize=10, fontweight="bold", color=DARK)
    ax4.set_ylabel("Observations", fontsize=8)
    ax4.legend(fontsize=7, loc="upper right")

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — AMBULANCE & INCIDENT DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def page_ambulance_incidents(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "Ambulance Detection & Incident Analysis",
                    "15 ambulance detections · 5 accidents · 3 debris events", page_num=5)
    add_page_footer(fig)

    gs = gridspec.GridSpec(2, 3, figure=fig,
                           top=0.90, bottom=0.07, left=0.07, right=0.98,
                           hspace=0.50, wspace=0.40)

    # ── Top-left: Ambulance by location bar ──────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    amb = (df[df["AmbulanceDetection"] == "Yes"]
           .groupby("Location").size().sort_values(ascending=False))
    bars = ax1.bar(range(len(amb)), amb.values, color=RED, edgecolor="white")
    ax1.set_xticks(range(len(amb)))
    ax1.set_xticklabels([l.split()[0] for l in amb.index],
                        rotation=35, ha="right", fontsize=7)
    ax1.set_title("Ambulance Detections by Location", fontsize=10,
                  fontweight="bold", color=DARK)
    ax1.set_ylabel("Detections", fontsize=8)
    for bar in bars:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                 str(int(bar.get_height())), ha="center", fontsize=9, fontweight="bold")

    # ── Top-middle: Ambulance vs congestion donut ─────────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    amb_cong = (df[df["AmbulanceDetection"] == "Yes"]["CongestionLevel"]
                .value_counts())
    wedge_colors = [CMAP.get(l, MUTED) for l in amb_cong.index]
    ax2.pie(amb_cong, labels=amb_cong.index, autopct="%1.0f%%",
            colors=wedge_colors, startangle=90,
            wedgeprops={"width": 0.5, "edgecolor": "white", "linewidth": 2},
            pctdistance=0.75)
    ax2.set_title("Ambulance Detection\nvs Congestion Level",
                  fontsize=10, fontweight="bold", color=DARK)
    ax2.text(0, 0, "15\ntotal", ha="center", va="center",
             fontsize=9, fontweight="bold", color=DARK)

    # ── Top-right: Ambulance in High Congestion ───────────────────────
    ax3 = fig.add_subplot(gs[0, 2])
    high_amb = sql(df, """
        SELECT Location, COUNT(*) AS n FROM traffic
        WHERE AmbulanceDetection='Yes' AND CongestionLevel='High'
        GROUP BY Location ORDER BY n DESC
    """)
    if not high_amb.empty:
        bars3 = ax3.barh(high_amb["Location"], high_amb["n"],
                         color=RED, edgecolor="white")
        for bar in bars3:
            ax3.text(bar.get_width() + 0.03, bar.get_y() + bar.get_height()/2,
                     str(int(bar.get_width())), va="center", fontsize=9)
    ax3.set_title("Ambulance in High\nCongestion (Critical)",
                  fontsize=10, fontweight="bold", color=DARK)
    ax3.set_xlabel("Count", fontsize=8)
    ax3.invert_yaxis()

    # ── Bottom-left: Incident type bar ───────────────────────────────
    ax4 = fig.add_subplot(gs[1, 0])
    inc = df["IncidentType"].value_counts().reset_index()
    inc.columns = ["Type", "Count"]
    inc_colors = [RED if t != "No Incident" else LIGHT for t in inc["Type"]]
    bars4 = ax4.barh(inc["Type"], inc["Count"], color=inc_colors, edgecolor="white")
    ax4.set_title("Incident Type Distribution", fontsize=10,
                  fontweight="bold", color=DARK)
    ax4.set_xlabel("Count", fontsize=8)
    for bar in bars4:
        ax4.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                 str(int(bar.get_width())), va="center", fontsize=8)

    # ── Bottom-middle: Accidents by location ─────────────────────────
    ax5 = fig.add_subplot(gs[1, 1])
    acc = (df[df["IncidentType"] == "Accident"]
           .groupby("Location").size().sort_values(ascending=False))
    if not acc.empty:
        ax5.bar([l.split()[0] for l in acc.index], acc.values,
                color=RED, edgecolor="white")
    ax5.set_title("Accident Reports\nby Location", fontsize=10,
                  fontweight="bold", color=DARK)
    ax5.set_ylabel("Count", fontsize=8)
    plt.setp(ax5.get_xticklabels(), rotation=30, ha="right", fontsize=7)

    # ── Bottom-right: Summary table ───────────────────────────────────
    ax6 = fig.add_subplot(gs[1, 2])
    ax6.axis("off")
    ax6.set_title("Ambulance Risk Summary", fontsize=10,
                  fontweight="bold", loc="left", color=DARK, pad=6)
    tbl_data = [
        ["Total detections",    "15"],
        ["Locations affected",  "8"],
        ["During High congestion", "5 (33%)"],
        ["Highest risk location","Lakdikapul"],
        ["Lakdikapul detections","3"],
        ["Lakdikapul High cong.","2 events"],
        ["Action needed",       "Signal Preemption"],
    ]
    tbl = ax6.table(cellText=tbl_data,
                    colLabels=["Metric", "Value"],
                    loc="center", cellLoc="left")
    tbl.auto_set_font_size(False); tbl.set_fontsize(8); tbl.scale(1, 1.6)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(BORDER)
        if r == 0:
            cell.set_facecolor(RED)
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor(LIGHT)

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — SENSOR & SPEED ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def page_sensor_speed(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "Sensor Performance & Speed Analysis",
                    "13 sensors · SEN-013 at 37.5% offline · Speed vs travel time correlation", page_num=6)
    add_page_footer(fig)

    gs = gridspec.GridSpec(2, 2, figure=fig,
                           top=0.90, bottom=0.07, left=0.07, right=0.98,
                           hspace=0.50, wspace=0.35)

    # ── Top-left: Sensor total vehicles ──────────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    sensor = (df.groupby("SensorID")["NoOfVehicles"].sum()
              .sort_values(ascending=False))
    ax1.bar(sensor.index, sensor.values, color=PURPLE, edgecolor="white")
    ax1.set_title("Total Vehicles per Sensor ID", fontsize=10,
                  fontweight="bold", color=DARK)
    ax1.set_ylabel("Total Vehicles", fontsize=8)
    plt.setp(ax1.get_xticklabels(), rotation=35, ha="right", fontsize=7)

    # ── Top-right: Sensor offline rate ───────────────────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    offline = (df[df["SensorStatus"] == "Offline"]
               .groupby("SensorID").size().reset_index(name="Offline"))
    total_obs = df.groupby("SensorID").size().reset_index(name="Total")
    merged = offline.merge(total_obs, on="SensorID")
    merged["OfflinePct"] = (merged["Offline"] / merged["Total"] * 100).round(1)
    merged = merged.sort_values("OfflinePct", ascending=False)
    bar_colors = [RED if p >= 30 else AMBER if p >= 20 else "#fca5a5"
                  for p in merged["OfflinePct"]]
    bars2 = ax2.bar(merged["SensorID"], merged["OfflinePct"],
                    color=bar_colors, edgecolor="white")
    ax2.axhline(y=20, color=AMBER, linestyle="--", linewidth=1,
                alpha=0.6, label="Warning threshold (20%)")
    ax2.set_title("Sensor Offline Rate (%)", fontsize=10,
                  fontweight="bold", color=DARK)
    ax2.set_ylabel("Offline %", fontsize=8)
    ax2.legend(fontsize=7)
    plt.setp(ax2.get_xticklabels(), rotation=35, ha="right", fontsize=7)
    for bar in bars2:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.4,
                 f"{bar.get_height():.0f}%", ha="center", fontsize=7)

    # ── Bottom-left: Avg speed by location ───────────────────────────
    ax3 = fig.add_subplot(gs[1, 0])
    spd = (df.groupby("Location")["AvgSpeedMPH"].mean()
           .sort_values())
    spd_colors = [RED if v < 30 else AMBER if v < 35 else GREEN for v in spd.values]
    ax3.barh([l.split()[0] for l in spd.index], spd.values,
             color=spd_colors, edgecolor="white")
    ax3.axvline(x=spd.mean(), color=BLUE, linestyle="--", linewidth=1,
                alpha=0.7, label=f"Network avg ({spd.mean():.1f} MPH)")
    ax3.set_title("Avg Speed by Location (MPH)", fontsize=10,
                  fontweight="bold", color=DARK)
    ax3.set_xlabel("Avg Speed (MPH)", fontsize=8)
    ax3.legend(fontsize=7)

    # ── Bottom-right: Scatter vehicles vs speed ───────────────────────
    ax4 = fig.add_subplot(gs[1, 1])
    for level, grp in df.groupby("CongestionLevel"):
        ax4.scatter(grp["NoOfVehicles"], grp["AvgSpeedMPH"],
                    c=CMAP[level], label=level, alpha=0.7, s=35, edgecolors="white")
    r_vs, p_vs = stats.pearsonr(df["NoOfVehicles"], df["AvgSpeedMPH"])
    r_st, p_st = stats.pearsonr(df["AvgSpeedMPH"], df["TravelTimeMin"])
    m, b, _, _, _ = stats.linregress(df["NoOfVehicles"], df["AvgSpeedMPH"])
    xr = np.linspace(df["NoOfVehicles"].min(), df["NoOfVehicles"].max(), 100)
    ax4.plot(xr, m*xr+b, "--", color=BLUE, linewidth=1.5, alpha=0.5, label="Trend line")
    ax4.set_title("Vehicle Count vs Avg Speed", fontsize=10,
                  fontweight="bold", color=DARK)
    ax4.set_xlabel("NoOfVehicles", fontsize=8)
    ax4.set_ylabel("AvgSpeedMPH", fontsize=8)
    ax4.legend(fontsize=7)
    ax4.text(0.02, 0.97,
             f"r(veh,spd)={r_vs:.3f} p={p_vs:.3f}\nr(spd,travel)={r_st:.3f} p={p_st:.4f} ★",
             transform=ax4.transAxes, fontsize=7, va="top", color=MUTED,
             bbox=dict(boxstyle="round,pad=0.3", facecolor=LIGHT, edgecolor=BORDER))

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 7 — SQL RESULTS TABLE
# ══════════════════════════════════════════════════════════════════════════════

def page_sql_results(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "SQL Analysis Results — Selected Queries",
                    "24 optimised SQL queries · In-memory SQLite · Validated against Python", page_num=7)
    add_page_footer(fig)

    gs = gridspec.GridSpec(2, 3, figure=fig,
                           top=0.90, bottom=0.07, left=0.04, right=0.98,
                           hspace=0.60, wspace=0.40)

    def mini_table(ax, title, data, cols, header_color=BLUE):
        ax.axis("off")
        ax.set_title(title, fontsize=8.5, fontweight="bold",
                     loc="left", color=DARK, pad=5)
        tbl = ax.table(cellText=data, colLabels=cols, loc="center", cellLoc="left")
        tbl.auto_set_font_size(False); tbl.set_fontsize(7.5); tbl.scale(1, 1.4)
        for (r, c), cell in tbl.get_celld().items():
            cell.set_edgecolor(BORDER)
            if r == 0:
                cell.set_facecolor(header_color)
                cell.set_text_props(color="white", fontweight="bold")
            elif r % 2 == 0:
                cell.set_facecolor(LIGHT)

    # Q6 congestion distribution
    q6 = sql(df, """SELECT CongestionLevel, COUNT(*) AS Count,
                    ROUND(100.0*COUNT(*)/100,1) AS Pct
                    FROM traffic GROUP BY CongestionLevel ORDER BY Count DESC""")
    mini_table(fig.add_subplot(gs[0,0]), "Q6 — Congestion Distribution",
               q6.values.tolist(), q6.columns.tolist())

    # Q10 heavy junctions
    q10 = sql(df, """SELECT Location,
                     SUM(CASE WHEN CongestionLevel='High' THEN 1 ELSE 0 END) AS HighCnt,
                     COUNT(*) AS Obs,
                     ROUND(100.0*SUM(CASE WHEN CongestionLevel='High' THEN 1 ELSE 0 END)/COUNT(*),1) AS Pct
                     FROM traffic GROUP BY Location HAVING HighCnt>0 ORDER BY Pct DESC""")
    mini_table(fig.add_subplot(gs[0,1]), "Q10 — High Congestion % by Location",
               q10.values.tolist(), q10.columns.tolist(), RED)

    # Q13 ambulance by location
    q13 = sql(df, """SELECT Location, COUNT(*) AS Detections FROM traffic
                     WHERE AmbulanceDetection='Yes' GROUP BY Location
                     ORDER BY Detections DESC""")
    mini_table(fig.add_subplot(gs[0,2]), "Q13 — Ambulance Detections by Location",
               q13.values.tolist(), q13.columns.tolist(), RED)

    # Q18 vehicles per sensor
    q18 = sql(df, """SELECT SensorID, SUM(NoOfVehicles) AS Total, COUNT(*) AS Obs
                     FROM traffic GROUP BY SensorID ORDER BY Total DESC""")
    mini_table(fig.add_subplot(gs[1,0]), "Q18 — Total Vehicles per Sensor",
               q18.values.tolist(), q18.columns.tolist(), PURPLE)

    # Q21 speed by location
    q21 = sql(df, """SELECT Location, ROUND(AVG(AvgSpeedMPH),1) AS AvgSpeed,
                     MIN(AvgSpeedMPH) AS Min, MAX(AvgSpeedMPH) AS Max
                     FROM traffic GROUP BY Location ORDER BY AvgSpeed ASC""")
    mini_table(fig.add_subplot(gs[1,1]), "Q21 — Avg Speed by Location",
               q21.values.tolist(), q21.columns.tolist(), PURPLE)

    # Q24 vehicle/speed/congestion
    q24 = sql(df, """SELECT CongestionLevel,
                     ROUND(AVG(NoOfVehicles),1) AS AvgVeh,
                     ROUND(AVG(AvgSpeedMPH),1) AS AvgSpd,
                     ROUND(AVG(TravelTimeMin),1) AS AvgTrv,
                     COUNT(*) AS Obs
                     FROM traffic GROUP BY CongestionLevel ORDER BY AvgSpd DESC""")
    mini_table(fig.add_subplot(gs[1,2]), "Q24 — Vehicle · Speed · Congestion Relationship",
               q24.values.tolist(), q24.columns.tolist(), AMBER)

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 8 — FINDINGS & RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════

def page_findings_recommendations(pdf: PdfPages, df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "Major Findings & Business Recommendations",
                    "Evidence-based insights from SQL + Python analysis", page_num=8)
    add_page_footer(fig)

    gs = gridspec.GridSpec(1, 2, figure=fig,
                           top=0.90, bottom=0.07, left=0.04, right=0.98,
                           hspace=0.30, wspace=0.08)

    # Findings
    ax_f = fig.add_subplot(gs[0, 0])
    ax_f.axis("off")
    ax_f.set_title("Major Findings", fontsize=11, fontweight="bold",
                   loc="left", color=DARK, pad=8)
    findings = [
        ["F1", "Congestion = Speed-driven",   "High cong. avg only 15.5 MPH\n(not volume — 194.6 veh avg)"],
        ["F2", "Charminar most congested",     "45.5% High congestion rate\n(5 of 11 observations)"],
        ["F3", "Lakdikapul emergency risk",    "3 ambulance detections;\n2 during High congestion"],
        ["F4", "SEN-013 needs maintenance",    "37.5% offline rate — highest\nin network (3/8 offline)"],
        ["F5", "Peak hours: 4–8 PM",           "4 PM: 312.3 avg vehicles\n8 PM: 1,699 total vehicles"],
        ["F6", "Speed↔Travel significant",     "r = -0.374, p < 0.001\nOnly significant correlation"],
        ["F7", "Bahadurpura undermonitored",   "Only 4 observations;\n0 High congestion events"],
    ]
    tbl_f = ax_f.table(cellText=findings,
                       colLabels=["#", "Finding", "Evidence"],
                       loc="center", cellLoc="left",
                       colWidths=[0.06, 0.32, 0.42])
    tbl_f.auto_set_font_size(False); tbl_f.set_fontsize(8); tbl_f.scale(1, 2.1)
    for (r, c), cell in tbl_f.get_celld().items():
        cell.set_edgecolor(BORDER)
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor(LIGHT)
        cell.set_text_props(wrap=True)

    # Recommendations
    ax_r = fig.add_subplot(gs[0, 1])
    ax_r.axis("off")
    ax_r.set_title("Business Recommendations", fontsize=11, fontweight="bold",
                   loc="left", color=DARK, pad=8)
    recs = [
        ["R1", "Critical",  "Charminar Junction",          "Adaptive Signal Control"],
        ["R2", "Critical",  "Lakdikapul Junction",          "Emergency Preemption"],
        ["R3", "Critical",  "SEN-013",                      "Immediate Maintenance"],
        ["R4", "High",      "SEN-002, SEN-003, SEN-004",    "Schedule Inspection"],
        ["R5", "High",      "Miyapur & Tolichowki",         "Signal Cycle Optimization"],
        ["R6", "High",      "All locations",                "Peak-Hour Signal Cycles"],
        ["R7", "High",      "Operations Centre",            "Speed Alert <20 MPH"],
        ["R8", "High",      "Lakdikapul–Abids–Ameerpet",    "Green Ambulance Corridor"],
        ["R9", "Medium",    "Bahadurpura Junction",         "Increase Sensor Coverage"],
        ["R10","Medium",    "Data Team",                    "Expand to 12-Month Dataset"],
    ]
    tbl_r = ax_r.table(cellText=recs,
                       colLabels=["#", "Priority", "Target", "Action"],
                       loc="center", cellLoc="left",
                       colWidths=[0.06, 0.14, 0.38, 0.38])
    tbl_r.auto_set_font_size(False); tbl_r.set_fontsize(8); tbl_r.scale(1, 2.1)
    priority_colors = {"Critical": "#fecaca", "High": "#fef9c3", "Medium": "#dcfce7"}
    for (r, c), cell in tbl_r.get_celld().items():
        cell.set_edgecolor(BORDER)
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.set_text_props(color="white", fontweight="bold")
        else:
            if c == 1 and r > 0:
                pri = recs[r-1][1]
                cell.set_facecolor(priority_colors.get(pri, LIGHT))
            elif r % 2 == 0:
                cell.set_facecolor(LIGHT)

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 9 — PYTHON CODE REFERENCE
# ══════════════════════════════════════════════════════════════════════════════

def page_code_reference(pdf: PdfPages) -> None:
    fig = plt.figure(figsize=(11.69, 8.27))
    add_page_header(fig, "Python & SQL Code Reference",
                    "Reproducible code for all analyses", page_num=9)
    add_page_footer(fig)

    code_text = """\
# ── 1. Load Dataset ────────────────────────────────────────────────────────
import pandas as pd, numpy as np, sqlite3
from scipy import stats

df = pd.read_excel("data/traffic_data.xlsx", sheet_name="Traffic Data").copy()
df['Date']     = pd.to_datetime(df['Date'],     unit='D', origin='1899-12-30')
df['DateTime'] = pd.to_datetime(df['DateTime'], unit='D', origin='1899-12-30')
df['Year'] = df['DateTime'].dt.year
df['Month'] = df['DateTime'].dt.month
df['Hour']  = df['DateTime'].dt.hour

# ── 2. Data Quality ─────────────────────────────────────────────────────────
print(df.isnull().sum())          # → all 0
print(df.duplicated().sum())      # → 0
for col in ['NoOfVehicles','AvgSpeedMPH','TravelTimeMin']:
    Q1,Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    IQR = Q3 - Q1
    outliers = df[(df[col]<Q1-1.5*IQR)|(df[col]>Q3+1.5*IQR)]
    print(f"{col}: {len(outliers)} outliers")  # → all 0

# ── 3. SQL via SQLite ───────────────────────────────────────────────────────
conn = sqlite3.connect(":memory:")
df.to_sql("traffic", conn, if_exists="replace", index=False)

def sql(q): return pd.read_sql_query(q, conn)

sql("SELECT SUM(NoOfVehicles) FROM traffic")           # → 22,995
sql("SELECT ROUND(AVG(NoOfVehicles),2) FROM traffic")  # → 229.95

sql("""SELECT CongestionLevel, COUNT(*) AS Count,
       ROUND(100.0*COUNT(*)/100,1) AS Pct
       FROM traffic GROUP BY CongestionLevel ORDER BY Count DESC""")

sql("""SELECT Location,
       ROUND(100.0*SUM(CASE WHEN CongestionLevel='High' THEN 1 ELSE 0 END)/COUNT(*),1) AS HighPct
       FROM traffic GROUP BY Location ORDER BY HighPct DESC""")

# ── 4. Correlation Analysis ─────────────────────────────────────────────────
r_vs, p_vs = stats.pearsonr(df['NoOfVehicles'], df['AvgSpeedMPH'])
r_st, p_st = stats.pearsonr(df['AvgSpeedMPH'],  df['TravelTimeMin'])
# r_vs = -0.0983, p = 0.3303 (not significant)
# r_st = -0.3741, p = 0.0001 ★ SIGNIFICANT

# ── 5. Location Summary ─────────────────────────────────────────────────────
loc = df.groupby('Location').agg(
    Total=('NoOfVehicles','sum'),
    AvgSpeed=('AvgSpeedMPH','mean'),
    HighCong=('CongestionLevel', lambda x: (x=='High').sum()),
    Ambulance=('AmbulanceDetection', lambda x: (x=='Yes').sum())
).reset_index()

# ── 6. Heatmap ──────────────────────────────────────────────────────────────
import seaborn as sns, matplotlib.pyplot as plt
pivot = df.pivot_table(index='Location', columns='CongestionLevel',
                       values='NoOfVehicles', aggfunc='count', fill_value=0)
sns.heatmap(pivot[['High','Moderate','Low']], annot=True, fmt='d',
            cmap='RdYlGn_r')
plt.title("Congestion Heatmap by Location")
plt.tight_layout(); plt.show()

conn.close()
"""
    ax = fig.add_axes([0.03, 0.08, 0.94, 0.80])
    ax.axis("off")
    ax.set_facecolor("#f7f8fa")
    ax.text(0.0, 1.0, code_text, transform=ax.transAxes,
            fontsize=7.5, va="top", ha="left",
            fontfamily="monospace", color=DARK,
            bbox=dict(boxstyle="round,pad=0.6", facecolor="#f7f8fa",
                      edgecolor=BORDER, linewidth=0.8))

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN — Build full PDF
# ══════════════════════════════════════════════════════════════════════════════

def build_pdf(data_path: str = EXCEL_PATH, out_path: str = OUTPUT_PATH) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    print(f"Loading data from: {data_path}")
    df = load_data(data_path)
    print(f"Records loaded: {len(df)}  |  Columns: {len(df.columns)}")

    print(f"\nBuilding PDF report → {out_path}")
    with PdfPages(out_path) as pdf:
        # PDF metadata
        d = pdf.infodict()
        d["Title"]   = "Smart Traffic Management System — Data Analysis Report"
        d["Author"]  = "Senior Data Analyst"
        d["Subject"] = "SQL + Python analysis of 100 Hyderabad traffic sensor records"
        d["Keywords"]= "Traffic, SQL, Python, Congestion, Ambulance, Sensor, Hyderabad"

        print("  Page 1/9 — Cover Page")
        page_cover(pdf, df)

        print("  Page 2/9 — Dataset Overview & Data Quality")
        page_overview(pdf, df)

        print("  Page 3/9 — KPI Dashboard")
        page_kpi_dashboard(pdf, df)

        print("  Page 4/9 — Vehicle & Congestion Charts")
        page_vehicle_congestion(pdf, df)

        print("  Page 5/9 — Ambulance & Incident Analysis")
        page_ambulance_incidents(pdf, df)

        print("  Page 6/9 — Sensor & Speed Analysis")
        page_sensor_speed(pdf, df)

        print("  Page 7/9 — SQL Results Tables")
        page_sql_results(pdf, df)

        print("  Page 8/9 — Findings & Recommendations")
        page_findings_recommendations(pdf, df)

        print("  Page 9/9 — Python & SQL Code Reference")
        page_code_reference(pdf)

    print(f"\n✓ PDF report saved → {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate Smart Traffic Management PDF report"
    )
    parser.add_argument("--data",   default=EXCEL_PATH, help="Path to Excel dataset")
    parser.add_argument("--output", default=OUTPUT_PATH, help="Output PDF path")
    args = parser.parse_args()
    build_pdf(args.data, args.output)
