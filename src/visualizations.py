"""
visualizations.py
-----------------
All 10 professional visualizations for the Smart Traffic Management analysis.

Charts:
    1.  KPI summary table
    2.  Bar chart  — Location-wise Total Vehicle Count
    3.  Donut chart — Congestion Level Distribution
    4.  Line chart — Monthly Traffic Trend
    5.  Heatmap   — Location-wise Congestion
    6.  Bar chart  — Ambulance Detections by Location
    7.  Bar chart  — Vehicle Count by Sensor ID
    8.  Scatter    — Vehicle Count vs Average Speed
    9.  Bar chart  — Accident Reports by Location
    10. Grouped bar — Year-wise Traffic by Congestion Level
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

# ── Style settings ────────────────────────────────────────────────────────────
PALETTE = {
    "High":     "#ef4444",
    "Moderate": "#f59e0b",
    "Low":      "#22c55e",
    "primary":  "#3b82d4",
    "purple":   "#7c5cd8",
}
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor":   "white",
    "axes.spines.top":  False,
    "axes.spines.right": False,
    "axes.grid":        True,
    "grid.color":       "#e5e7eb",
    "grid.linewidth":   0.6,
    "font.size":        10,
})
OUTPUT_DIR = "outputs/"


def _save(fig: plt.Figure, name: str) -> None:
    path = f"{OUTPUT_DIR}{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"  Saved → {path}")
    plt.close(fig)


# ── Chart 1 — KPI Table ───────────────────────────────────────────────────────

def chart_kpi_table(df: pd.DataFrame) -> None:
    """Display key KPIs as a styled table figure."""
    kpis = {
        "Total Vehicles Recorded":        f"{df['NoOfVehicles'].sum():,}",
        "Avg Vehicles per Observation":    f"{df['NoOfVehicles'].mean():.2f}",
        "Average Speed (MPH)":             f"{df['AvgSpeedMPH'].mean():.2f}",
        "Average Travel Time (min)":       f"{df['TravelTimeMin'].mean():.2f}",
        "Total Ambulance Detections":      f"{(df['AmbulanceDetection']=='Yes').sum()}",
        "High Congestion Observations":    f"{(df['CongestionLevel']=='High').sum()} (30%)",
        "Low Congestion Observations":     f"{(df['CongestionLevel']=='Low').sum()} (44%)",
        "Moderate Congestion Observations":f"{(df['CongestionLevel']=='Moderate').sum()} (26%)",
        "Total Accident Incidents":        f"{(df['IncidentType']=='Accident').sum()}",
        "Total Sensor Offline Readings":   f"{(df['SensorStatus']=='Offline').sum()}",
    }

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.axis("off")
    table_data = [[k, v] for k, v in kpis.items()]
    tbl = ax.table(
        cellText=table_data,
        colLabels=["KPI", "Value"],
        cellLoc="left", loc="center",
        colWidths=[0.68, 0.32],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.scale(1, 1.5)
    for (r, c), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#3b82d4")
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#f7f8fa")
        cell.set_edgecolor("#e5e7eb")

    ax.set_title("Smart Traffic Management — Key KPIs", fontsize=13, fontweight="bold", pad=10)
    _save(fig, "01_kpi_table")


# ── Chart 2 — Location-wise Vehicle Count ────────────────────────────────────

def chart_location_vehicles(df: pd.DataFrame) -> None:
    loc_totals = (
        df.groupby("Location")["NoOfVehicles"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    fig, ax = plt.subplots(figsize=(11, 5))
    bars = ax.bar(
        loc_totals["Location"],
        loc_totals["NoOfVehicles"],
        color=PALETTE["primary"],
        edgecolor="white",
        linewidth=0.5,
    )
    for bar in bars:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 15,
            f"{int(bar.get_height()):,}",
            ha="center", va="bottom", fontsize=8,
        )
    ax.set_title("Total Vehicles by Location", fontsize=13, fontweight="bold")
    ax.set_xlabel("Location")
    ax.set_ylabel("Total Vehicles")
    plt.xticks(rotation=35, ha="right", fontsize=8)
    plt.tight_layout()
    _save(fig, "02_location_vehicle_count")


# ── Chart 3 — Congestion Donut Chart ─────────────────────────────────────────

def chart_congestion_donut(df: pd.DataFrame) -> None:
    counts = df["CongestionLevel"].value_counts()
    labels = counts.index.tolist()
    colors = [PALETTE.get(l, "#ccc") for l in labels]

    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(
        counts,
        labels=labels,
        autopct="%1.1f%%",
        colors=colors,
        startangle=90,
        pctdistance=0.75,
        wedgeprops={"width": 0.5, "edgecolor": "white", "linewidth": 2},
    )
    for t in autotexts:
        t.set_fontsize(10)
        t.set_fontweight("bold")
    ax.set_title("Congestion Level Distribution\n(n = 100 observations)",
                 fontsize=13, fontweight="bold")
    plt.tight_layout()
    _save(fig, "03_congestion_donut")


# ── Chart 4 — Monthly Traffic Trend ──────────────────────────────────────────

def chart_monthly_trend(df: pd.DataFrame) -> None:
    monthly = (
        df.groupby(["Year", "Month", "MonthName"])["NoOfVehicles"]
        .sum()
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    monthly["Label"] = monthly["MonthName"] + " " + monthly["Year"].astype(str)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly["Label"], monthly["NoOfVehicles"],
            marker="o", color=PALETTE["primary"], linewidth=2.5, markersize=7)
    ax.fill_between(monthly["Label"], monthly["NoOfVehicles"],
                    alpha=0.08, color=PALETTE["primary"])

    for _, row in monthly.iterrows():
        ax.annotate(
            f"{int(row['NoOfVehicles']):,}",
            (row["Label"], row["NoOfVehicles"]),
            textcoords="offset points", xytext=(0, 8),
            ha="center", fontsize=8,
        )

    ax.set_title("Monthly Vehicle Volume (May – Oct 2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Vehicles")
    plt.xticks(rotation=15)
    plt.tight_layout()
    _save(fig, "04_monthly_trend")


# ── Chart 5 — Congestion Heatmap ─────────────────────────────────────────────

def chart_congestion_heatmap(df: pd.DataFrame) -> None:
    pivot = df.pivot_table(
        index="Location",
        columns="CongestionLevel",
        values="NoOfVehicles",
        aggfunc="count",
        fill_value=0,
    )
    # Ensure consistent column order
    for col in ["High", "Moderate", "Low"]:
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[["High", "Moderate", "Low"]]

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(
        pivot,
        annot=True,
        fmt="d",
        cmap="RdYlGn_r",
        linewidths=0.5,
        linecolor="#e5e7eb",
        ax=ax,
        cbar_kws={"label": "Observation Count"},
    )
    ax.set_title("Congestion Count Heatmap by Location", fontsize=13, fontweight="bold")
    ax.set_xlabel("Congestion Level")
    ax.set_ylabel("Location")
    plt.xticks(rotation=0)
    plt.yticks(rotation=0)
    plt.tight_layout()
    _save(fig, "05_congestion_heatmap")


# ── Chart 6 — Ambulance Detections by Location ───────────────────────────────

def chart_ambulance_by_location(df: pd.DataFrame) -> None:
    amb = (
        df[df["AmbulanceDetection"] == "Yes"]
        .groupby("Location")
        .size()
        .sort_values(ascending=False)
        .reset_index(name="Detections")
    )
    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.bar(
        amb["Location"], amb["Detections"],
        color=PALETTE["High"], edgecolor="white",
    )
    for bar in bars:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.05,
            str(int(bar.get_height())),
            ha="center", va="bottom", fontsize=9, fontweight="bold",
        )
    ax.set_title("Ambulance Detections by Location (Total = 15)",
                 fontsize=13, fontweight="bold")
    ax.set_xlabel("Location")
    ax.set_ylabel("Ambulance Detections")
    plt.xticks(rotation=35, ha="right", fontsize=8)
    plt.tight_layout()
    _save(fig, "06_ambulance_by_location")


# ── Chart 7 — Vehicle Count by Sensor ID ─────────────────────────────────────

def chart_sensor_comparison(df: pd.DataFrame) -> None:
    sensor = (
        df.groupby("SensorID")["NoOfVehicles"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    fig, ax = plt.subplots(figsize=(11, 4))
    bars = ax.bar(
        sensor["SensorID"], sensor["NoOfVehicles"],
        color=PALETTE["purple"], edgecolor="white",
    )
    for bar in bars:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 10,
            f"{int(bar.get_height()):,}",
            ha="center", va="bottom", fontsize=8,
        )
    ax.set_title("Total Vehicles Detected per Sensor ID", fontsize=13, fontweight="bold")
    ax.set_xlabel("Sensor ID")
    ax.set_ylabel("Total Vehicles")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    _save(fig, "07_sensor_comparison")


# ── Chart 8 — Scatter: Vehicle Count vs Average Speed ────────────────────────

def chart_scatter_speed_vehicles(df: pd.DataFrame) -> None:
    color_map = {
        "High":     PALETTE["High"],
        "Moderate": PALETTE["Moderate"],
        "Low":      PALETTE["Low"],
    }

    fig, ax = plt.subplots(figsize=(9, 5))
    for level, group in df.groupby("CongestionLevel"):
        ax.scatter(
            group["NoOfVehicles"],
            group["AvgSpeedMPH"],
            c=color_map[level],
            label=level,
            alpha=0.75,
            edgecolors="white",
            linewidths=0.4,
            s=60,
        )

    # Regression line
    m, b, r, p, _ = __import__("scipy").stats.linregress(
        df["NoOfVehicles"], df["AvgSpeedMPH"]
    )
    x_range = np.linspace(df["NoOfVehicles"].min(), df["NoOfVehicles"].max(), 100)
    ax.plot(x_range, m * x_range + b, "--", color="#3b82d4",
            linewidth=1.5, alpha=0.6, label=f"Trend (r={r:.3f})")

    ax.set_title("Vehicle Count vs Average Speed\nColoured by Congestion Level",
                 fontsize=13, fontweight="bold")
    ax.set_xlabel("Number of Vehicles (per observation)")
    ax.set_ylabel("Average Speed (MPH)")
    ax.legend(title="Congestion Level", fontsize=9)
    ax.text(0.02, 0.97, f"Pearson r = {r:.4f}  |  p = {p:.4f}",
            transform=ax.transAxes, fontsize=8, va="top", color="#57606a")
    plt.tight_layout()
    _save(fig, "08_scatter_speed_vehicles")


# ── Chart 9 — Accident Reports by Location ───────────────────────────────────

def chart_accident_reports(df: pd.DataFrame) -> None:
    # All incident types
    incidents = df["IncidentType"].value_counts().reset_index()
    incidents.columns = ["IncidentType", "Count"]
    incidents = incidents[incidents["IncidentType"] != "No Incident"]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    # Left: incident type breakdown
    axes[0].barh(incidents["IncidentType"], incidents["Count"],
                 color=PALETTE["High"], edgecolor="white")
    axes[0].set_title("Incident Type Distribution\n(excl. No Incident)",
                      fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Count")
    for i, v in enumerate(incidents["Count"]):
        axes[0].text(v + 0.05, i, str(v), va="center", fontsize=9)

    # Right: accidents by location
    acc = (
        df[df["IncidentType"] == "Accident"]
        .groupby("Location")
        .size()
        .sort_values(ascending=False)
        .reset_index(name="Accidents")
    )
    axes[1].bar(acc["Location"], acc["Accidents"],
                color=PALETTE["High"], edgecolor="white")
    axes[1].set_title("Accident Reports by Location", fontsize=11, fontweight="bold")
    axes[1].set_ylabel("Accidents")
    plt.setp(axes[1].get_xticklabels(), rotation=35, ha="right", fontsize=8)

    plt.suptitle("Traffic Incident Analysis", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    _save(fig, "09_accident_reports")


# ── Chart 10 — Year-wise Traffic Comparison ──────────────────────────────────

def chart_yearly_comparison(df: pd.DataFrame) -> None:
    """Grouped bar: total vehicles and avg speed by congestion level per year."""
    yearly_cong = (
        df.groupby(["Year", "CongestionLevel"])
        .agg(TotalVehicles=("NoOfVehicles", "sum"),
             AvgSpeed=("AvgSpeedMPH", "mean"),
             Count=("NoOfVehicles", "count"))
        .reset_index()
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    cong_order = ["High", "Moderate", "Low"]
    colors = [PALETTE[c] for c in cong_order]

    # Total vehicles per congestion level
    subset = yearly_cong[yearly_cong["CongestionLevel"].isin(cong_order)]
    x = np.arange(len(cong_order))
    bars = axes[0].bar(x, [
        subset[subset["CongestionLevel"] == c]["TotalVehicles"].sum()
        for c in cong_order
    ], color=colors, edgecolor="white", width=0.5)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(cong_order)
    axes[0].set_title("Total Vehicles by Congestion Level (2025)", fontsize=11, fontweight="bold")
    axes[0].set_ylabel("Total Vehicles")
    for bar in bars:
        axes[0].text(bar.get_x() + bar.get_width() / 2,
                     bar.get_height() + 50,
                     f"{int(bar.get_height()):,}",
                     ha="center", fontsize=9, fontweight="bold")

    # Avg speed per congestion level
    bars2 = axes[1].bar(x, [
        subset[subset["CongestionLevel"] == c]["AvgSpeed"].mean()
        for c in cong_order
    ], color=colors, edgecolor="white", width=0.5)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(cong_order)
    axes[1].set_title("Average Speed by Congestion Level (2025)", fontsize=11, fontweight="bold")
    axes[1].set_ylabel("Avg Speed (MPH)")
    for bar in bars2:
        axes[1].text(bar.get_x() + bar.get_width() / 2,
                     bar.get_height() + 0.3,
                     f"{bar.get_height():.1f}",
                     ha="center", fontsize=9, fontweight="bold")

    plt.suptitle("Year-wise Traffic Comparison — 2025", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    _save(fig, "10_yearly_comparison")


# ── Run all charts ────────────────────────────────────────────────────────────

def run_all_charts(df: pd.DataFrame) -> None:
    """Generate and save all 10 visualizations."""
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("\n" + "=" * 60)
    print("GENERATING ALL VISUALIZATIONS")
    print("=" * 60)

    chart_kpi_table(df)
    chart_location_vehicles(df)
    chart_congestion_donut(df)
    chart_monthly_trend(df)
    chart_congestion_heatmap(df)
    chart_ambulance_by_location(df)
    chart_sensor_comparison(df)
    chart_scatter_speed_vehicles(df)
    chart_accident_reports(df)
    chart_yearly_comparison(df)

    print(f"\n✓ All 10 charts saved to ./{OUTPUT_DIR}")
