"""
dashboard.py
============
Smart Traffic Management System — Dashboard Generator
Produces all KPIs, SQL results, charts, and a 2-page PDF dashboard.

Usage:
    python dashboard.py
    python dashboard.py --data path/to/file.xlsx
    python dashboard.py --no-pdf        # charts only, skip PDF

Output:
    outputs/01_kpi_cards.png
    outputs/02_location_vehicles.png
    outputs/03_congestion_donut.png
    outputs/04_monthly_trend.png
    outputs/05_congestion_heatmap.png
    outputs/06_ambulance_locations.png
    outputs/07_sensor_comparison.png
    outputs/08_scatter_speed.png
    outputs/09_avg_speed_location.png
    outputs/10_yearly_congestion.png
    outputs/Smart_Traffic_Dashboard.pdf
"""

import argparse, os, sqlite3, warnings
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")

# ── Constants ─────────────────────────────────────────────────
EXCEL_PATH  = "data/traffic_management_dashboard_ready_100_records_one_datetime.xlsx"
OUT_DIR     = "outputs/"
PDF_PATH    = "outputs/Smart_Traffic_Dashboard.pdf"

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
    "font.family":       "DejaVu Sans",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.grid":         True,
    "grid.color":        BORDER,
    "grid.linewidth":    0.5,
    "axes.facecolor":    "white",
    "figure.facecolor":  "white",
})


# ══════════════════════════════════════════════════════════════
# DATA LOADING
# ══════════════════════════════════════════════════════════════

def load_data(path: str) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Traffic Data").copy()
    df["Date"]     = pd.to_datetime(df["Date"],     unit="D", origin="1899-12-30")
    df["DateTime"] = pd.to_datetime(df["DateTime"], unit="D", origin="1899-12-30")
    df["Year"]     = df["DateTime"].dt.year
    df["Month"]    = df["DateTime"].dt.month
    df["MonthName"]= df["DateTime"].dt.strftime("%b")
    df["Hour"]     = df["DateTime"].dt.hour
    return df


def sql(df: pd.DataFrame, query: str) -> pd.DataFrame:
    conn = sqlite3.connect(":memory:")
    df.to_sql("traffic", conn, if_exists="replace", index=False)
    r = pd.read_sql_query(query, conn)
    conn.close()
    return r


def compute_kpis(df: pd.DataFrame) -> dict:
    r_st, p_st = stats.pearsonr(df["AvgSpeedMPH"], df["TravelTimeMin"])
    r_vs, p_vs = stats.pearsonr(df["NoOfVehicles"], df["AvgSpeedMPH"])
    return {
        "total_vehicles":    int(df["NoOfVehicles"].sum()),
        "avg_vehicles":      round(df["NoOfVehicles"].mean(), 2),
        "avg_speed":         round(df["AvgSpeedMPH"].mean(), 2),
        "avg_travel":        round(df["TravelTimeMin"].mean(), 2),
        "total_ambulance":   int((df["AmbulanceDetection"] == "Yes").sum()),
        "total_accidents":   int((df["IncidentType"] == "Accident").sum()),
        "high_cong_pct":     round(100 * (df["CongestionLevel"] == "High").sum() / len(df), 1),
        "mod_cong_pct":      round(100 * (df["CongestionLevel"] == "Moderate").sum() / len(df), 1),
        "low_cong_pct":      round(100 * (df["CongestionLevel"] == "Low").sum() / len(df), 1),
        "offline_pct":       round(100 * (df["SensorStatus"] == "Offline").sum() / len(df), 1),
        "corr_speed_travel": round(r_st, 4),
        "p_speed_travel":    round(p_st, 4),
        "corr_veh_speed":    round(r_vs, 4),
        "p_veh_speed":       round(p_vs, 4),
        "total_records":     len(df),
        "total_locations":   df["Location"].nunique(),
        "total_sensors":     df["SensorID"].nunique(),
    }


def save(fig, name: str) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    path = f"{OUT_DIR}{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"  Saved → {path}")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════
# CHART 1 — KPI CARDS
# ══════════════════════════════════════════════════════════════

def chart_kpi(kpis: dict) -> plt.Figure:
    fig, axes = plt.subplots(2, 6, figsize=(16, 4))
    fig.patch.set_facecolor(LIGHT)

    cards = [
        (f"{kpis['total_vehicles']:,}", "Total Vehicles",         BLUE,   "Sum · 100 observations"),
        (f"{kpis['avg_vehicles']}",     "Avg Vehicles / Obs",     BLUE,   "Range: 36 – 420"),
        (f"{kpis['avg_speed']} MPH",    "Average Speed",          PURPLE, "High:15.5 | Low:40.3"),
        (f"{kpis['avg_travel']} min",   "Avg Travel Time",        PURPLE, "High:45.3 | Low:38.4"),
        (f"{kpis['total_ambulance']}",  "Ambulance Detections",   RED,    "15% of observations"),
        (f"{kpis['total_accidents']}",  "Accident Incidents",     RED,    "5 locations affected"),
        (f"{kpis['high_cong_pct']}%",   "High Congestion",        RED,    "30 / 100 observations"),
        (f"{kpis['mod_cong_pct']}%",    "Moderate Congestion",    AMBER,  "26 / 100 observations"),
        (f"{kpis['low_cong_pct']}%",    "Low Congestion",         GREEN,  "44 / 100 observations"),
        (f"{kpis['offline_pct']}%",     "Sensor Offline Rate",    AMBER,  "SEN-013: 37.5%"),
        (f"r={kpis['corr_speed_travel']}","Speed↔Travel (Pearson)",BLUE,  "p<0.001 ★ Significant"),
        ("Koti Crossroads",             "Busiest Junction",       BLUE,   "1,765 total vehicles"),
    ]

    for idx, (val, label, color, sub) in enumerate(cards):
        r, c = divmod(idx, 6)
        ax = axes[r][c]
        ax.set_facecolor("white")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.axis("off")
        # top colour strip
        ax.add_patch(plt.Rectangle((0, 0.88), 1, 0.12,
                     transform=ax.transAxes, color=color, clip_on=False))
        ax.text(0.5, 0.56, val,   ha="center", va="center",
                fontsize=16, fontweight="bold", color=color)
        ax.text(0.5, 0.33, label, ha="center", va="center",
                fontsize=8.5, fontweight="600", color=DARK)
        ax.text(0.5, 0.12, sub,   ha="center", va="center",
                fontsize=7.5, color=MUTED)
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_edgecolor(BORDER)

    fig.suptitle("Smart Traffic Management System — KPI Dashboard",
                 fontsize=14, fontweight="bold", color=DARK, y=1.02)
    plt.tight_layout(pad=0.6)
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 2 — LOCATION VEHICLE COUNT
# ══════════════════════════════════════════════════════════════

def chart_location_vehicles(df: pd.DataFrame) -> plt.Figure:
    loc = df.groupby("Location")["NoOfVehicles"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(12, 5))
    colors = [BLUE if i < 2 else "#60a5fa" if i < 5 else "#93c5fd"
              for i in range(len(loc))]
    bars = ax.bar(loc.index, loc.values, color=colors, edgecolor="white")
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 10,
                f"{int(b.get_height()):,}", ha="center", fontsize=8)
    ax.set_title("Total Vehicles by Location", fontsize=13, fontweight="bold")
    ax.set_ylabel("Total Vehicles")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 3 — CONGESTION DONUT
# ══════════════════════════════════════════════════════════════

def chart_congestion_donut(df: pd.DataFrame) -> plt.Figure:
    counts = df["CongestionLevel"].value_counts()
    colors = [CMAP.get(l, MUTED) for l in counts.index]
    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autos = ax.pie(
        counts, labels=counts.index, autopct="%1.1f%%",
        colors=colors, startangle=90, pctdistance=0.75,
        wedgeprops={"width": 0.52, "edgecolor": "white", "linewidth": 2},
    )
    for t in autos:
        t.set_fontsize(10); t.set_fontweight("bold")
    ax.text(0, 0, "100\nobs", ha="center", va="center",
            fontsize=12, fontweight="bold", color=DARK)
    ax.set_title("Congestion Level Distribution (n=100)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 4 — MONTHLY TREND
# ══════════════════════════════════════════════════════════════

def chart_monthly_trend(df: pd.DataFrame) -> plt.Figure:
    m = (df.groupby(["Year", "Month", "MonthName"])["NoOfVehicles"]
         .sum().reset_index().sort_values(["Year", "Month"]))
    m["Label"] = m["MonthName"] + " " + m["Year"].astype(str)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(m["Label"], m["NoOfVehicles"], marker="o", color=BLUE,
            linewidth=2.5, markersize=7)
    ax.fill_between(m["Label"], m["NoOfVehicles"], alpha=0.07, color=BLUE)
    for _, row in m.iterrows():
        ax.annotate(f"{int(row['NoOfVehicles']):,}",
                    (row["Label"], row["NoOfVehicles"]),
                    xytext=(0, 8), textcoords="offset points",
                    ha="center", fontsize=8)
    ax.set_title("Monthly Vehicle Volume (May – Oct 2025)",
                 fontsize=13, fontweight="bold")
    ax.set_ylabel("Total Vehicles")
    plt.xticks(rotation=15)
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 5 — CONGESTION HEATMAP
# ══════════════════════════════════════════════════════════════

def chart_congestion_heatmap(df: pd.DataFrame) -> plt.Figure:
    pivot = df.pivot_table(index="Location", columns="CongestionLevel",
                           values="NoOfVehicles", aggfunc="count", fill_value=0)
    for c in ["High", "Moderate", "Low"]:
        if c not in pivot.columns:
            pivot[c] = 0
    pivot = pivot[["High", "Moderate", "Low"]]
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(pivot, annot=True, fmt="d", cmap="RdYlGn_r",
                linewidths=0.5, linecolor=BORDER, ax=ax,
                cbar_kws={"label": "Observation Count"})
    ax.set_title("Congestion Heatmap by Location", fontsize=13, fontweight="bold")
    ax.set_xlabel("Congestion Level"); ax.set_ylabel("")
    plt.xticks(rotation=0); plt.yticks(rotation=0)
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 6 — AMBULANCE BY LOCATION
# ══════════════════════════════════════════════════════════════

def chart_ambulance(df: pd.DataFrame) -> plt.Figure:
    amb = (df[df["AmbulanceDetection"] == "Yes"]
           .groupby("Location").size().sort_values(ascending=False))
    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.bar(amb.index, amb.values, color=RED, edgecolor="white")
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.05,
                str(int(b.get_height())), ha="center", fontsize=10, fontweight="bold")
    ax.set_title("Ambulance Detections by Location (Total = 15)",
                 fontsize=13, fontweight="bold")
    ax.set_ylabel("Ambulance Detections")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 7 — SENSOR COMPARISON
# ══════════════════════════════════════════════════════════════

def chart_sensors(df: pd.DataFrame) -> plt.Figure:
    sensor = (df.groupby("SensorID")["NoOfVehicles"].sum()
              .sort_values(ascending=False))
    offline = (df[df["SensorStatus"] == "Offline"]
               .groupby("SensorID").size())
    colors = [RED if offline.get(s, 0) >= 3
              else AMBER if offline.get(s, 0) >= 2
              else PURPLE
              for s in sensor.index]
    fig, ax = plt.subplots(figsize=(12, 4))
    bars = ax.bar(sensor.index, sensor.values, color=colors, edgecolor="white")
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 10,
                f"{int(b.get_height()):,}", ha="center", fontsize=7.5)
    # Legend
    ax.legend(handles=[
        mpatches.Patch(color=RED,    label="Critical offline (≥3)"),
        mpatches.Patch(color=AMBER,  label="Warning offline (≥2)"),
        mpatches.Patch(color=PURPLE, label="Normal"),
    ], fontsize=8, loc="lower right")
    ax.set_title("Total Vehicles per Sensor ID (colour = offline severity)",
                 fontsize=13, fontweight="bold")
    ax.set_ylabel("Total Vehicles")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 8 — SCATTER: VEHICLES vs SPEED
# ══════════════════════════════════════════════════════════════

def chart_scatter(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9, 5))
    for level, grp in df.groupby("CongestionLevel"):
        ax.scatter(grp["NoOfVehicles"], grp["AvgSpeedMPH"],
                   c=CMAP[level], label=level, alpha=0.75,
                   s=55, edgecolors="white", linewidths=0.4)
    r, p = stats.pearsonr(df["NoOfVehicles"], df["AvgSpeedMPH"])
    m, b = np.polyfit(df["NoOfVehicles"], df["AvgSpeedMPH"], 1)
    xr = np.linspace(df["NoOfVehicles"].min(), df["NoOfVehicles"].max(), 100)
    ax.plot(xr, m * xr + b, "--", color=BLUE, linewidth=1.5,
            alpha=0.5, label="Trend line")
    ax.set_title("Vehicle Count vs Avg Speed — by Congestion Level",
                 fontsize=13, fontweight="bold")
    ax.set_xlabel("Number of Vehicles (per observation)")
    ax.set_ylabel("Avg Speed (MPH)")
    ax.legend(title="Congestion Level", fontsize=9)
    ax.text(0.02, 0.97, f"r = {r:.4f}  |  p = {p:.4f} (not significant)",
            transform=ax.transAxes, fontsize=8, va="top", color=MUTED,
            bbox=dict(boxstyle="round,pad=0.3", facecolor=LIGHT, edgecolor=BORDER))
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 9 — AVG SPEED BY LOCATION (Horizontal bar)
# ══════════════════════════════════════════════════════════════

def chart_speed_location(df: pd.DataFrame) -> plt.Figure:
    spd = df.groupby("Location")["AvgSpeedMPH"].mean().sort_values()
    colors = [RED if v < 30 else AMBER if v < 35 else GREEN for v in spd.values]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(spd.index, spd.values, color=colors, edgecolor="white")
    ax.axvline(spd.mean(), color=BLUE, linestyle="--", linewidth=1.5,
               alpha=0.7, label=f"Network avg ({spd.mean():.1f} MPH)")
    for b in bars:
        ax.text(b.get_width() + 0.2, b.get_y() + b.get_height() / 2,
                f"{b.get_width():.1f}", va="center", fontsize=8.5)
    ax.set_title("Average Speed by Location (MPH)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Avg Speed (MPH)")
    ax.legend(fontsize=9)
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# CHART 10 — YEAR-WISE CONGESTION
# ══════════════════════════════════════════════════════════════

def chart_yearly(df: pd.DataFrame) -> plt.Figure:
    cong_order = ["High", "Moderate", "Low"]
    colors = [RED, AMBER, GREEN]
    fig, axes = plt.subplots(1, 3, figsize=(13, 5))

    # Vehicles by congestion
    totals = [df[df["CongestionLevel"] == c]["NoOfVehicles"].sum() for c in cong_order]
    bars = axes[0].bar(cong_order, totals, color=colors, edgecolor="white", width=0.5)
    axes[0].set_title("Total Vehicles\nby Congestion Level", fontsize=11, fontweight="bold")
    axes[0].set_ylabel("Total Vehicles")
    for b in bars:
        axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 50,
                     f"{int(b.get_height()):,}", ha="center", fontsize=9, fontweight="bold")

    # Avg speed by congestion
    speeds = [df[df["CongestionLevel"] == c]["AvgSpeedMPH"].mean() for c in cong_order]
    bars2 = axes[1].bar(cong_order, speeds, color=colors, edgecolor="white", width=0.5)
    axes[1].set_title("Avg Speed (MPH)\nby Congestion Level", fontsize=11, fontweight="bold")
    axes[1].set_ylabel("Avg Speed (MPH)")
    for b in bars2:
        axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.3,
                     f"{b.get_height():.1f}", ha="center", fontsize=9, fontweight="bold")

    # Avg travel time by congestion
    travels = [df[df["CongestionLevel"] == c]["TravelTimeMin"].mean() for c in cong_order]
    bars3 = axes[2].bar(cong_order, travels, color=colors, edgecolor="white", width=0.5)
    axes[2].set_title("Avg Travel Time (min)\nby Congestion Level",
                      fontsize=11, fontweight="bold")
    axes[2].set_ylabel("Avg Travel Time (min)")
    for b in bars3:
        axes[2].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.3,
                     f"{b.get_height():.1f}", ha="center", fontsize=9, fontweight="bold")

    fig.suptitle("2025 — Traffic Breakdown by Congestion Level",
                 fontsize=13, fontweight="bold")
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════
# PDF DASHBOARD (Page 1 + Page 2)
# ══════════════════════════════════════════════════════════════

def _header(fig, title, subtitle, page_num):
    fig.patches.append(FancyBboxPatch(
        (0, 0.955), 1, 0.045, transform=fig.transFigure,
        boxstyle="square,pad=0", facecolor=BLUE, edgecolor="none", zorder=5))
    fig.text(0.015, 0.975, title, fontsize=12, fontweight="bold",
             color="white", va="center", transform=fig.transFigure, zorder=6)
    fig.text(0.015, 0.960, subtitle, fontsize=8, color="#cce0ff",
             va="center", transform=fig.transFigure, zorder=6)
    fig.text(0.985, 0.968, f"Page {page_num}", fontsize=8, color="white",
             va="center", ha="right", transform=fig.transFigure, zorder=6)


def _footer(fig):
    fig.patches.append(FancyBboxPatch(
        (0, 0), 1, 0.025, transform=fig.transFigure,
        boxstyle="square,pad=0", facecolor=LIGHT, edgecolor=BORDER, zorder=5))
    fig.text(0.5, 0.012,
             "Smart Traffic Management System  ·  SQL & Python  ·  Hyderabad 2025  ·  Made with IBM Bob",
             ha="center", fontsize=7, color=MUTED,
             transform=fig.transFigure, zorder=6)


def build_pdf(df: pd.DataFrame, kpis: dict, path: str) -> None:
    import matplotlib.patches as mpatches_local

    with PdfPages(path) as pdf:
        d = pdf.infodict()
        d["Title"]   = "Smart Traffic Management Dashboard"
        d["Author"]  = "Senior Data Analyst"
        d["Subject"] = "SQL + Python Dashboard — Hyderabad Traffic 2025"

        # ── PAGE 1: KPIs + 4 Charts ───────────────────────────
        fig1 = plt.figure(figsize=(16.54, 11.69))
        _header(fig1, "Smart Traffic Management System — Page 1: Overview Dashboard",
                "KPIs · Location Vehicles · Congestion · Monthly Trend · Heatmap", page_num=1)
        _footer(fig1)
        gs1 = gridspec.GridSpec(3, 4, figure=fig1,
                                top=0.92, bottom=0.05, left=0.05, right=0.98,
                                hspace=0.5, wspace=0.35)

        # Row 0: 8 KPI cards
        kpi_items = [
            (f"{kpis['total_vehicles']:,}", "Total Vehicles",     BLUE),
            (f"{kpis['avg_speed']} MPH",   "Avg Speed",          PURPLE),
            (f"{kpis['total_ambulance']}",  "Ambulances",         RED),
            (f"{kpis['avg_travel']} min",   "Avg Travel Time",    AMBER),
            (f"{kpis['high_cong_pct']}%",   "High Congestion",    RED),
            (f"{kpis['low_cong_pct']}%",    "Low Congestion",     GREEN),
            (f"{kpis['offline_pct']}%",     "Sensor Offline",     AMBER),
            (f"{kpis['total_accidents']}",  "Accidents",          RED),
        ]
        for i, (val, label, color) in enumerate(kpi_items):
            ax = fig1.add_subplot(gs1[0, i % 4])
            if i == 4:
                ax = fig1.add_subplot(gs1[0, 0])  # skip — handled below
            ax = fig1.add_axes([0.05 + (i % 4) * 0.235,
                                0.78 if i < 4 else 0.655,
                                0.21, 0.09])
            ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
            ax.set_facecolor(LIGHT)
            ax.add_patch(plt.Rectangle((0, 0.85), 1, 0.15,
                         transform=ax.transAxes, color=color))
            ax.text(0.5, 0.52, val,   ha="center", va="center",
                    fontsize=15, fontweight="bold", color=color)
            ax.text(0.5, 0.26, label, ha="center", va="center",
                    fontsize=8, fontweight="600", color=DARK)
            for sp in ax.spines.values():
                sp.set_visible(True); sp.set_edgecolor(BORDER)

        # Row 1-2: 4 charts
        positions = [(1, 0), (1, 1), (1, 2), (1, 3)]
        chart_fns = [
            lambda: _ax_location_vehicles(df),
            lambda: _ax_congestion_donut(df),
            lambda: _ax_monthly_trend(df),
            lambda: _ax_heatmap(df),
        ]
        for (r, c), fn in zip(positions, chart_fns):
            ax = fig1.add_subplot(gs1[1:, c])
            fn()(ax)

        pdf.savefig(fig1, bbox_inches="tight")
        plt.close(fig1)

        # ── PAGE 2: Ambulance + Sensor + Scatter + Findings ───
        fig2 = plt.figure(figsize=(16.54, 11.69))
        _header(fig2, "Smart Traffic Management System — Page 2: Analysis & Insights",
                "Ambulance · Sensor · Scatter · SQL Results · Findings · Recommendations",
                page_num=2)
        _footer(fig2)
        gs2 = gridspec.GridSpec(2, 3, figure=fig2,
                                top=0.92, bottom=0.05, left=0.05, right=0.98,
                                hspace=0.45, wspace=0.35)

        ax_a = fig2.add_subplot(gs2[0, 0])
        _ax_ambulance(df)(ax_a)
        ax_b = fig2.add_subplot(gs2[0, 1])
        _ax_sensor_offline(df)(ax_b)
        ax_c = fig2.add_subplot(gs2[0, 2])
        _ax_scatter(df)(ax_c)
        ax_d = fig2.add_subplot(gs2[1, 0])
        _ax_speed_loc(df)(ax_d)
        ax_e = fig2.add_subplot(gs2[1, 1])
        _ax_findings_table(ax_e)
        ax_f = fig2.add_subplot(gs2[1, 2])
        _ax_recs_table(ax_f)

        pdf.savefig(fig2, bbox_inches="tight")
        plt.close(fig2)

    print(f"\n✓ PDF dashboard saved → {path}")


# ── Inline axis-draw helpers for PDF ──────────────────────────

def _ax_location_vehicles(df):
    def draw(ax):
        loc = df.groupby("Location")["NoOfVehicles"].sum().sort_values(ascending=False)
        clrs = [BLUE if i < 2 else "#60a5fa" if i < 5 else "#93c5fd"
                for i in range(len(loc))]
        ax.bar(range(len(loc)), loc.values, color=clrs, edgecolor="white")
        ax.set_xticks(range(len(loc)))
        ax.set_xticklabels([l.split()[0] for l in loc.index],
                           rotation=35, ha="right", fontsize=7)
        ax.set_title("Total Vehicles by Location", fontsize=10, fontweight="bold")
        ax.set_ylabel("Vehicles", fontsize=8)
    return draw

def _ax_congestion_donut(df):
    def draw(ax):
        c = df["CongestionLevel"].value_counts()
        ax.pie(c, labels=c.index, autopct="%1.1f%%",
               colors=[CMAP.get(l, MUTED) for l in c.index],
               startangle=90, pctdistance=0.75,
               wedgeprops={"width": 0.5, "edgecolor": "white"})
        ax.set_title("Congestion Distribution", fontsize=10, fontweight="bold")
    return draw

def _ax_monthly_trend(df):
    def draw(ax):
        m = (df.groupby(["Year","Month","MonthName"])["NoOfVehicles"]
             .sum().reset_index().sort_values(["Year","Month"]))
        m["L"] = m["MonthName"] + " " + m["Year"].astype(str)
        ax.plot(m["L"], m["NoOfVehicles"], marker="o", color=BLUE,
                linewidth=2, markersize=5)
        ax.fill_between(m["L"], m["NoOfVehicles"], alpha=0.07, color=BLUE)
        ax.set_title("Monthly Vehicle Trend", fontsize=10, fontweight="bold")
        ax.set_ylabel("Vehicles", fontsize=8)
        plt.setp(ax.get_xticklabels(), rotation=20, fontsize=7)
    return draw

def _ax_heatmap(df):
    def draw(ax):
        p = df.pivot_table(index="Location", columns="CongestionLevel",
                           values="NoOfVehicles", aggfunc="count", fill_value=0)
        for c in ["High","Moderate","Low"]:
            if c not in p.columns: p[c] = 0
        sns.heatmap(p[["High","Moderate","Low"]], annot=True, fmt="d",
                    cmap="RdYlGn_r", linewidths=0.4, ax=ax, cbar=False,
                    annot_kws={"size": 7})
        ax.set_title("Congestion Heatmap", fontsize=10, fontweight="bold")
        ax.set_xlabel(""); ax.set_ylabel("")
        plt.setp(ax.get_yticklabels(), fontsize=6.5)
    return draw

def _ax_ambulance(df):
    def draw(ax):
        a = (df[df["AmbulanceDetection"]=="Yes"]
             .groupby("Location").size().sort_values(ascending=False))
        ax.bar(range(len(a)), a.values, color=RED, edgecolor="white")
        ax.set_xticks(range(len(a)))
        ax.set_xticklabels([l.split()[0] for l in a.index],
                           rotation=35, ha="right", fontsize=7)
        ax.set_title("Ambulance Detections", fontsize=10, fontweight="bold")
        ax.set_ylabel("Count", fontsize=8)
    return draw

def _ax_sensor_offline(df):
    def draw(ax):
        off = df[df["SensorStatus"]=="Offline"].groupby("SensorID").size()
        tot = df.groupby("SensorID").size()
        pct = (off / tot * 100).fillna(0).sort_values(ascending=False)
        clrs = [RED if v>=30 else AMBER if v>=20 else "#fca5a5" for v in pct.values]
        ax.bar(pct.index, pct.values, color=clrs, edgecolor="white")
        ax.axhline(20, color=AMBER, linestyle="--", linewidth=1,
                   alpha=0.7, label="Warning (20%)")
        ax.set_title("Sensor Offline Rate (%)", fontsize=10, fontweight="bold")
        ax.set_ylabel("Offline %", fontsize=8)
        ax.legend(fontsize=7)
        plt.setp(ax.get_xticklabels(), rotation=35, ha="right", fontsize=7)
    return draw

def _ax_scatter(df):
    def draw(ax):
        for level, grp in df.groupby("CongestionLevel"):
            ax.scatter(grp["NoOfVehicles"], grp["AvgSpeedMPH"],
                       c=CMAP[level], label=level, alpha=0.7, s=30)
        r, p = stats.pearsonr(df["NoOfVehicles"], df["AvgSpeedMPH"])
        ax.set_title(f"Vehicles vs Speed  r={r:.3f}", fontsize=10, fontweight="bold")
        ax.set_xlabel("NoOfVehicles", fontsize=8)
        ax.set_ylabel("AvgSpeedMPH", fontsize=8)
        ax.legend(fontsize=7)
    return draw

def _ax_speed_loc(df):
    def draw(ax):
        s = df.groupby("Location")["AvgSpeedMPH"].mean().sort_values()
        clrs = [RED if v<30 else AMBER if v<35 else GREEN for v in s.values]
        ax.barh([l.split()[0] for l in s.index], s.values, color=clrs, edgecolor="white")
        ax.axvline(s.mean(), color=BLUE, linestyle="--", linewidth=1.2, alpha=0.7)
        ax.set_title("Avg Speed by Location", fontsize=10, fontweight="bold")
        ax.set_xlabel("MPH", fontsize=8)
    return draw

def _ax_findings_table(ax):
    ax.axis("off")
    ax.set_title("Major Findings", fontsize=10, fontweight="bold",
                 loc="left", color=DARK, pad=5)
    rows = [
        ["F1", "High cong. = speed-driven (15.5 MPH, not volume)"],
        ["F2", "Charminar: 45.5% High congestion — worst junction"],
        ["F3", "Lakdikapul: 3 ambulances, 2 in High congestion ⚠"],
        ["F4", "SEN-013: 37.5% offline — immediate maintenance"],
        ["F5", "Peak hours: 4–8 PM & 10–11 PM"],
        ["F6", "Speed↔Travel: r=−0.374, p<0.001 ★ significant"],
        ["F7", "Bahadurpura: only 4 observations — blind spot risk"],
    ]
    tbl = ax.table(cellText=rows, colLabels=["#","Finding"],
                   loc="center", cellLoc="left", colWidths=[0.08, 0.72])
    tbl.auto_set_font_size(False); tbl.set_fontsize(8); tbl.scale(1, 1.9)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(BORDER)
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor(LIGHT)

def _ax_recs_table(ax):
    ax.axis("off")
    ax.set_title("Business Recommendations", fontsize=10, fontweight="bold",
                 loc="left", color=DARK, pad=5)
    rows = [
        ["R1", "Critical", "Adaptive Signal — Charminar"],
        ["R2", "Critical", "Emergency Preemption — Lakdikapul"],
        ["R3", "Critical", "Sensor Maintenance — SEN-013"],
        ["R4", "High",     "Inspect SEN-002, 003, 004"],
        ["R5", "High",     "Signal Optimize — Miyapur & Tolichowki"],
        ["R6", "High",     "Peak-Hour Cycles (4–8 PM)"],
        ["R7", "High",     "Speed Alert Threshold <20 MPH"],
        ["R8", "High",     "Green Corridor — Lakdikapul–Ameerpet"],
        ["R9", "Medium",   "Expand Sensors — Bahadurpura"],
        ["R10","Medium",   "Extend Dataset to 12 Months"],
    ]
    tbl = ax.table(cellText=rows, colLabels=["#","Priority","Action"],
                   loc="center", cellLoc="left",
                   colWidths=[0.08, 0.18, 0.54])
    tbl.auto_set_font_size(False); tbl.set_fontsize(8); tbl.scale(1, 1.75)
    pclr = {"Critical":"#fecaca","High":"#fef9c3","Medium":"#dcfce7"}
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(BORDER)
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.set_text_props(color="white", fontweight="bold")
        else:
            if c == 1 and r > 0:
                cell.set_facecolor(pclr.get(rows[r-1][1], LIGHT))
            elif r % 2 == 0:
                cell.set_facecolor(LIGHT)


# ══════════════════════════════════════════════════════════════
# MAIN PIPELINE
# ══════════════════════════════════════════════════════════════

import matplotlib.patches as mpatches

def run(data_path: str, skip_pdf: bool = False) -> None:
    print("=" * 55)
    print("  SMART TRAFFIC MANAGEMENT — DASHBOARD GENERATOR")
    print("=" * 55)

    print("\n[1/3] Loading data...")
    df = load_data(data_path)
    kpis = compute_kpis(df)
    print(f"      Records: {kpis['total_records']}  |  Locations: {kpis['total_locations']}  |  Sensors: {kpis['total_sensors']}")

    print("\n[2/3] Generating charts...")
    charts = [
        ("01_kpi_cards",        chart_kpi(kpis)),
        ("02_location_vehicles",chart_location_vehicles(df)),
        ("03_congestion_donut", chart_congestion_donut(df)),
        ("04_monthly_trend",    chart_monthly_trend(df)),
        ("05_congestion_heatmap",chart_congestion_heatmap(df)),
        ("06_ambulance",        chart_ambulance(df)),
        ("07_sensors",          chart_sensors(df)),
        ("08_scatter_speed",    chart_scatter(df)),
        ("09_speed_location",   chart_speed_location(df)),
        ("10_yearly_congestion",chart_yearly(df)),
    ]
    for name, fig in charts:
        save(fig, name)

    if not skip_pdf:
        print("\n[3/3] Building 2-page PDF dashboard...")
        build_pdf(df, kpis, PDF_PATH)
    else:
        print("\n[3/3] PDF skipped (--no-pdf).")

    print("\n" + "=" * 55)
    print("  DONE")
    print(f"  Charts → {OUT_DIR}")
    if not skip_pdf:
        print(f"  PDF    → {PDF_PATH}")
    print("=" * 55)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Smart Traffic Dashboard Generator")
    parser.add_argument("--data",   default=EXCEL_PATH)
    parser.add_argument("--no-pdf", action="store_true")
    args = parser.parse_args()
    run(args.data, skip_pdf=args.no_pdf)
