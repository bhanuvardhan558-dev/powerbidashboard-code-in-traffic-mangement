"""
sql_analysis.py
---------------
All 24 SQL business queries for the Smart Traffic Management dataset.
Runs against an in-memory SQLite database populated from the DataFrame.

Usage
-----
    from src.sql_analysis import run_all_queries
    results = run_all_queries(df)
"""

import sqlite3
import pandas as pd


def _connect(df: pd.DataFrame) -> sqlite3.Connection:
    """Load DataFrame into an in-memory SQLite database and return the connection."""
    conn = sqlite3.connect(":memory:")
    df.to_sql("traffic", conn, if_exists="replace", index=False)
    return conn


def _run(conn: sqlite3.Connection, label: str, sql: str) -> pd.DataFrame:
    result = pd.read_sql_query(sql, conn)
    print(f"\n{'─'*60}")
    print(f"  {label}")
    print(f"{'─'*60}")
    print(result.to_string(index=False))
    return result


def run_all_queries(df: pd.DataFrame) -> dict:
    """
    Execute all 24 SQL queries and return a dict of {label: DataFrame}.

    Parameters
    ----------
    df : pd.DataFrame
        Transformed traffic DataFrame (from data_loader.load_dataset).

    Returns
    -------
    dict[str, pd.DataFrame]
    """
    conn = _connect(df)
    results = {}

    # ── VEHICLE ANALYSIS ─────────────────────────────────────────────

    results["Q1_total_vehicles"] = _run(conn,
        "Q1 | Total Number of Vehicles Recorded",
        "SELECT SUM(NoOfVehicles) AS TotalVehicles FROM traffic"
    )

    results["Q2_avg_vehicles"] = _run(conn,
        "Q2 | Average Vehicle Count per Observation",
        "SELECT ROUND(AVG(NoOfVehicles), 2) AS AvgVehicleCount FROM traffic"
    )

    results["Q3_highest_location"] = _run(conn,
        "Q3 | Location with Highest Total Vehicle Count",
        """
        SELECT Location, SUM(NoOfVehicles) AS TotalVehicles
        FROM traffic
        GROUP BY Location
        ORDER BY TotalVehicles DESC
        LIMIT 1
        """
    )

    results["Q4_lowest_location"] = _run(conn,
        "Q4 | Location with Lowest Total Vehicle Count",
        """
        SELECT Location, SUM(NoOfVehicles) AS TotalVehicles
        FROM traffic
        GROUP BY Location
        ORDER BY TotalVehicles ASC
        LIMIT 1
        """
    )

    results["Q5a_daily_trend"] = _run(conn,
        "Q5a | Daily Vehicle Trend (Top 10 Days)",
        """
        SELECT DATE(DateTime) AS Day,
               SUM(NoOfVehicles) AS DailyVehicles,
               COUNT(*) AS Observations
        FROM traffic
        GROUP BY Day
        ORDER BY DailyVehicles DESC
        LIMIT 10
        """
    )

    results["Q5b_monthly_trend"] = _run(conn,
        "Q5b | Monthly Vehicle Trend",
        """
        SELECT strftime('%Y-%m', DateTime) AS YearMonth,
               SUM(NoOfVehicles) AS MonthlyVehicles,
               COUNT(*) AS Observations
        FROM traffic
        GROUP BY YearMonth
        ORDER BY YearMonth
        """
    )

    results["Q5c_yearly_trend"] = _run(conn,
        "Q5c | Yearly Vehicle Trend",
        """
        SELECT strftime('%Y', DateTime) AS Year,
               SUM(NoOfVehicles) AS YearlyVehicles,
               COUNT(*) AS Observations
        FROM traffic
        GROUP BY Year
        ORDER BY Year
        """
    )

    # ── CONGESTION ANALYSIS ──────────────────────────────────────────

    results["Q6_congestion_distribution"] = _run(conn,
        "Q6 | Congestion Level Distribution",
        """
        SELECT CongestionLevel,
               COUNT(*) AS Count,
               ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM traffic), 1) AS Percentage
        FROM traffic
        GROUP BY CongestionLevel
        ORDER BY Count DESC
        """
    )

    results["Q7_highest_congestion_locations"] = _run(conn,
        "Q7 | Locations with Highest High-Congestion Count",
        """
        SELECT Location, COUNT(*) AS HighCongestionCount
        FROM traffic
        WHERE CongestionLevel = 'High'
        GROUP BY Location
        ORDER BY HighCongestionCount DESC
        """
    )

    results["Q8_lowest_congestion_locations"] = _run(conn,
        "Q8 | Locations with Most Low-Congestion Observations",
        """
        SELECT Location, COUNT(*) AS LowCongestionCount
        FROM traffic
        WHERE CongestionLevel = 'Low'
        GROUP BY Location
        ORDER BY LowCongestionCount DESC
        """
    )

    results["Q9_peak_traffic_periods"] = _run(conn,
        "Q9 | Peak Traffic Periods by Hour of Day",
        """
        SELECT Hour,
               SUM(NoOfVehicles) AS TotalVehicles,
               ROUND(AVG(NoOfVehicles), 1) AS AvgVehicles,
               COUNT(*) AS Observations
        FROM traffic
        GROUP BY Hour
        ORDER BY TotalVehicles DESC
        LIMIT 10
        """
    )

    results["Q10_consistently_heavy_junctions"] = _run(conn,
        "Q10 | Junctions Consistently Experiencing Heavy Traffic",
        """
        SELECT Location,
               SUM(CASE WHEN CongestionLevel = 'High' THEN 1 ELSE 0 END) AS HighCount,
               COUNT(*) AS TotalObs,
               ROUND(
                   100.0 * SUM(CASE WHEN CongestionLevel = 'High' THEN 1 ELSE 0 END) / COUNT(*),
                   1
               ) AS HighPct
        FROM traffic
        GROUP BY Location
        HAVING HighCount > 0
        ORDER BY HighPct DESC
        """
    )

    # ── AMBULANCE DETECTION ──────────────────────────────────────────

    results["Q11_total_ambulance"] = _run(conn,
        "Q11 | Total Ambulance Detections",
        "SELECT COUNT(*) AS TotalAmbulanceDetections FROM traffic WHERE AmbulanceDetection = 'Yes'"
    )

    results["Q12_ambulance_locations"] = _run(conn,
        "Q12 | Locations Recording Ambulance Detections",
        """
        SELECT DISTINCT Location
        FROM traffic
        WHERE AmbulanceDetection = 'Yes'
        ORDER BY Location
        """
    )

    results["Q13_ambulance_by_location"] = _run(conn,
        "Q13 | Ambulance Detections Count by Location",
        """
        SELECT Location, COUNT(*) AS AmbulanceDetections
        FROM traffic
        WHERE AmbulanceDetection = 'Yes'
        GROUP BY Location
        ORDER BY AmbulanceDetections DESC
        """
    )

    results["Q14_ambulance_vs_congestion"] = _run(conn,
        "Q14 | Ambulance Detection vs Congestion Level",
        """
        SELECT CongestionLevel, COUNT(*) AS AmbulanceDetections
        FROM traffic
        WHERE AmbulanceDetection = 'Yes'
        GROUP BY CongestionLevel
        ORDER BY AmbulanceDetections DESC
        """
    )

    results["Q15_ambulance_in_high_congestion"] = _run(conn,
        "Q15 | Ambulance Detections at High-Congestion Locations",
        """
        SELECT Location, COUNT(*) AS AmbulanceInHighCongestion
        FROM traffic
        WHERE AmbulanceDetection = 'Yes' AND CongestionLevel = 'High'
        GROUP BY Location
        ORDER BY AmbulanceInHighCongestion DESC
        """
    )

    # ── LOCATION & SENSOR ANALYSIS ───────────────────────────────────

    results["Q16_unique_locations"] = _run(conn,
        "Q16 | All Unique Traffic Locations",
        "SELECT DISTINCT Location FROM traffic ORDER BY Location"
    )

    results["Q17_sensors_per_location"] = _run(conn,
        "Q17 | Sensor IDs Available at Each Location",
        """
        SELECT Location,
               GROUP_CONCAT(DISTINCT SensorID) AS SensorIDs,
               COUNT(DISTINCT SensorID) AS SensorCount
        FROM traffic
        GROUP BY Location
        ORDER BY Location
        """
    )

    results["Q18_vehicles_per_sensor"] = _run(conn,
        "Q18 | Total Vehicles Detected by Each Sensor",
        """
        SELECT SensorID,
               SUM(NoOfVehicles) AS TotalVehicles,
               COUNT(*) AS Observations,
               ROUND(AVG(NoOfVehicles), 1) AS AvgVehiclesPerObs
        FROM traffic
        GROUP BY SensorID
        ORDER BY TotalVehicles DESC
        """
    )

    results["Q19_sensor_extremes"] = _run(conn,
        "Q19 | Sensors Recording Highest and Lowest Traffic",
        """
        SELECT SensorID, SUM(NoOfVehicles) AS TotalVehicles, 'Highest' AS Rank
        FROM traffic GROUP BY SensorID ORDER BY TotalVehicles DESC LIMIT 1
        UNION ALL
        SELECT SensorID, SUM(NoOfVehicles) AS TotalVehicles, 'Lowest' AS Rank
        FROM traffic GROUP BY SensorID ORDER BY TotalVehicles ASC LIMIT 1
        """
    )

    results["Q20_offline_sensors"] = _run(conn,
        "Q20 | Sensors with Offline / Missing Readings",
        """
        SELECT SensorID,
               COUNT(*) AS OfflineReadings,
               ROUND(100.0 * COUNT(*) / (
                   SELECT COUNT(*) FROM traffic t2 WHERE t2.SensorID = traffic.SensorID
               ), 1) AS OfflinePct
        FROM traffic
        WHERE SensorStatus = 'Offline'
        GROUP BY SensorID
        ORDER BY OfflineReadings DESC
        """
    )

    # ── ADDITIONAL ANALYSIS ──────────────────────────────────────────

    results["Q21_avg_speed_by_location"] = _run(conn,
        "Q21 | Average Vehicle Speed by Location",
        """
        SELECT Location,
               ROUND(AVG(AvgSpeedMPH), 2) AS AvgSpeed_MPH,
               MIN(AvgSpeedMPH) AS MinSpeed,
               MAX(AvgSpeedMPH) AS MaxSpeed
        FROM traffic
        GROUP BY Location
        ORDER BY AvgSpeed_MPH ASC
        """
    )

    results["Q22_accidents_by_location"] = _run(conn,
        "Q22 | Accident Reports by Location",
        """
        SELECT Location, COUNT(*) AS AccidentCount
        FROM traffic
        WHERE IncidentType = 'Accident'
        GROUP BY Location
        ORDER BY AccidentCount DESC
        """
    )

    results["Q23_yearly_conditions"] = _run(conn,
        "Q23 | Traffic Conditions Across Years",
        """
        SELECT strftime('%Y', DateTime) AS Year,
               CongestionLevel,
               COUNT(*) AS Count,
               SUM(NoOfVehicles) AS TotalVehicles,
               ROUND(AVG(AvgSpeedMPH), 1) AS AvgSpeed,
               ROUND(AVG(TravelTimeMin), 1) AS AvgTravelTime
        FROM traffic
        GROUP BY Year, CongestionLevel
        ORDER BY Year, CongestionLevel
        """
    )

    results["Q24_vehicle_speed_congestion"] = _run(conn,
        "Q24 | Relationship: Vehicle Count, Speed & Congestion",
        """
        SELECT CongestionLevel,
               ROUND(AVG(NoOfVehicles), 1) AS AvgVehicles,
               ROUND(AVG(AvgSpeedMPH), 1) AS AvgSpeed_MPH,
               ROUND(AVG(TravelTimeMin), 1) AS AvgTravelTime_Min,
               COUNT(*) AS Observations
        FROM traffic
        GROUP BY CongestionLevel
        ORDER BY AvgSpeed_MPH DESC
        """
    )

    conn.close()
    print("\n✓ All 24 SQL queries completed.")
    return results
