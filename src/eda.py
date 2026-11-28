"""
eda.py
------
Exploratory Data Analysis (EDA) and statistical analysis for the
Smart Traffic Management dataset.

Covers:
  - Descriptive statistics
  - Missing values & duplicate check
  - Outlier detection (IQR method)
  - Pearson correlation tests
  - Location-wise & sensor-wise summary tables
  - Congestion-level breakdown
"""

import pandas as pd
import numpy as np
from scipy import stats


# ─────────────────────────────────────────────────────────────────────────────
# 1. BASIC DATA QUALITY CHECKS
# ─────────────────────────────────────────────────────────────────────────────

def data_quality_report(df: pd.DataFrame) -> dict:
    """
    Run a full data quality check and print the results.

    Returns a dict with keys:
        missing_values, duplicate_rows, outliers, dtypes
    """
    print("=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)

    # Missing values
    missing = df.isnull().sum()
    print("\nMissing Values:")
    print(missing.to_string())

    # Duplicates
    dup_count = df.duplicated().sum()
    print(f"\nDuplicate Rows: {dup_count}")

    # Outliers — IQR method on numeric columns
    numeric_cols = ["NoOfVehicles", "AvgSpeedMPH", "TravelTimeMin"]
    outlier_report = {}
    print("\nOutlier Detection (IQR Method):")
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        n_out = len(df[(df[col] < lower) | (df[col] > upper)])
        outlier_report[col] = {
            "Q1": round(Q1, 2), "Q3": round(Q3, 2),
            "IQR": round(IQR, 2), "lower": round(lower, 2),
            "upper": round(upper, 2), "outliers": n_out,
        }
        print(f"  {col:20s} | lower={lower:.1f}  upper={upper:.1f}  outliers={n_out}")

    return {
        "missing_values": missing,
        "duplicate_rows": dup_count,
        "outliers": outlier_report,
        "dtypes": df.dtypes,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 2. DESCRIPTIVE STATISTICS
# ─────────────────────────────────────────────────────────────────────────────

def descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Return and print descriptive statistics for numeric columns."""
    cols = ["NoOfVehicles", "AvgSpeedMPH", "TravelTimeMin"]
    desc = df[cols].describe().round(2)
    print("\nDescriptive Statistics:")
    print(desc.to_string())
    return desc


def value_distribution(df: pd.DataFrame) -> None:
    """Print value counts for all categorical columns."""
    cat_cols = ["CongestionLevel", "AmbulanceDetection", "SensorStatus", "IncidentType"]
    for col in cat_cols:
        print(f"\n{col} Distribution:")
        print(df[col].value_counts().to_string())


# ──────────────────────────���──────────────────────────────────────────────────
# 3. CORRELATION ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def correlation_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute Pearson correlations between numeric columns and
    report statistical significance (p-values).

    Returns the correlation matrix as a DataFrame.
    """
    cols = ["NoOfVehicles", "AvgSpeedMPH", "TravelTimeMin"]
    corr_matrix = df[cols].corr().round(4)

    print("\nPearson Correlation Matrix:")
    print(corr_matrix.to_string())

    # Individual tests
    pairs = [
        ("NoOfVehicles", "AvgSpeedMPH"),
        ("NoOfVehicles", "TravelTimeMin"),
        ("AvgSpeedMPH",  "TravelTimeMin"),
    ]
    print("\nPairwise Pearson Correlation Tests:")
    print(f"{'Pair':<40} {'r':>8} {'p-value':>10} {'Significant?':>14}")
    print("-" * 76)
    for col_a, col_b in pairs:
        r, p = stats.pearsonr(df[col_a], df[col_b])
        sig = "YES ★" if p < 0.05 else "no"
        print(f"{col_a} ↔ {col_b:<20} {r:>8.4f} {p:>10.4f} {sig:>14}")

    return corr_matrix


# ─────────────────────────────────────────────────────────────────────────────
# 4. LOCATION-WISE SUMMARY
# ─────────────────────────────────────────────────────────────────────────────

def location_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute a comprehensive per-location summary table.

    Columns returned:
        Location, TotalVehicles, AvgVehicles, AvgSpeed, AvgTravel,
        Observations, HighCongestion, HighCongPct, AmbulanceDetections, Accidents
    """
    summary = df.groupby("Location").agg(
        TotalVehicles=("NoOfVehicles", "sum"),
        AvgVehicles=("NoOfVehicles", "mean"),
        AvgSpeed=("AvgSpeedMPH", "mean"),
        AvgTravel=("TravelTimeMin", "mean"),
        Observations=("SensorID", "count"),
        HighCongestion=("CongestionLevel", lambda x: (x == "High").sum()),
        AmbulanceDetections=("AmbulanceDetection", lambda x: (x == "Yes").sum()),
        Accidents=("IncidentType", lambda x: (x == "Accident").sum()),
    ).reset_index()

    summary["HighCongPct"] = (
        summary["HighCongestion"] / summary["Observations"] * 100
    ).round(1)

    summary = summary.round({"AvgVehicles": 1, "AvgSpeed": 2, "AvgTravel": 2})
    summary = summary.sort_values("TotalVehicles", ascending=False)

    print("\nLocation-wise Summary:")
    print(summary.to_string(index=False))
    return summary


# ─────────────────────────────────────────────────────────────────────────────
# 5. SENSOR-WISE SUMMARY
# ─────────────────────────────────────────────────────────────────────────────

def sensor_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-sensor vehicle totals and offline rate."""
    total_per_sensor = df.groupby("SensorID").agg(
        TotalVehicles=("NoOfVehicles", "sum"),
        Observations=("NoOfVehicles", "count"),
        OfflineReadings=("SensorStatus", lambda x: (x == "Offline").sum()),
    ).reset_index()

    total_per_sensor["OfflinePct"] = (
        total_per_sensor["OfflineReadings"] / total_per_sensor["Observations"] * 100
    ).round(1)

    total_per_sensor = total_per_sensor.sort_values("TotalVehicles", ascending=False)

    print("\nSensor-wise Summary:")
    print(total_per_sensor.to_string(index=False))
    return total_per_sensor


# ─────────────────────────────────────────────────────────────────────────────
# 6. MONTHLY TREND
# ─────────────────────────────────────────────────────────────────────────────

def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Return monthly vehicle totals sorted chronologically."""
    trend = (
        df.groupby(["Year", "Month", "MonthName"])["NoOfVehicles"]
        .sum()
        .reset_index()
        .sort_values(["Year", "Month"])
        .rename(columns={"NoOfVehicles": "MonthlyVehicles"})
    )
    trend["Label"] = trend["MonthName"] + " " + trend["Year"].astype(str)
    print("\nMonthly Vehicle Trend:")
    print(trend[["Label", "MonthlyVehicles", "Month"]].to_string(index=False))
    return trend


# ─────────────────────────────────────────────────────────────────────────────
# 7. CONGESTION vs SPEED vs TRAVEL TIME
# ─────────────────────────────────────────────────────────────────────────────

def congestion_speed_travel(df: pd.DataFrame) -> pd.DataFrame:
    """Avg vehicle count, speed, and travel time broken down by congestion level."""
    result = df.groupby("CongestionLevel").agg(
        AvgVehicles=("NoOfVehicles", "mean"),
        AvgSpeed=("AvgSpeedMPH", "mean"),
        AvgTravelTime=("TravelTimeMin", "mean"),
        Count=("NoOfVehicles", "count"),
    ).round(2).reset_index()

    print("\nCongestion Level vs Speed vs Travel Time:")
    print(result.to_string(index=False))
    return result


# ─────────────────────────────────────────────────────────────────────────────
# 8. FULL EDA PIPELINE (convenience wrapper)
# ─────────────────────────────────────────────────────────────────────────────

def run_full_eda(df: pd.DataFrame) -> dict:
    """
    Run all EDA functions in order and return results as a dict.

    Returns
    -------
    dict with keys:
        quality, desc_stats, corr_matrix, loc_summary,
        sensor_summary, monthly, cong_speed
    """
    print("\n" + "=" * 60)
    print("FULL EDA PIPELINE")
    print("=" * 60)

    return {
        "quality": data_quality_report(df),
        "desc_stats": descriptive_stats(df),
        "corr_matrix": correlation_analysis(df),
        "loc_summary": location_summary(df),
        "sensor_summary": sensor_summary(df),
        "monthly": monthly_trend(df),
        "cong_speed": congestion_speed_travel(df),
    }
