-- ============================================================
-- Smart Traffic Management System
-- SQL Queries for Dashboard (SQLite / PostgreSQL / MySQL)
-- Dataset: 100 records · 10 Hyderabad Junctions
-- ============================================================

-- ── Q1: Total Vehicles ───────────────────────────────────────
SELECT SUM(NoOfVehicles) AS TotalVehicles
FROM traffic;
-- Result: 22,995

-- ── Q2: Average Vehicle Count ────────────────────────────────
SELECT ROUND(AVG(NoOfVehicles), 2) AS AvgVehicleCount
FROM traffic;
-- Result: 229.95

-- ── Q3: Highest Vehicle Count Location ───────────────────────
SELECT Location, SUM(NoOfVehicles) AS TotalVehicles
FROM traffic
GROUP BY Location
ORDER BY TotalVehicles DESC
LIMIT 1;
-- Result: Koti Crossroads — 1,765

-- ── Q4: Lowest Vehicle Count Location ────────────────────────
SELECT Location, SUM(NoOfVehicles) AS TotalVehicles
FROM traffic
GROUP BY Location
ORDER BY TotalVehicles ASC
LIMIT 1;
-- Result: Bahadurpura Junction — 720

-- ── Q5a: Monthly Vehicle Trend ───────────────────────────────
SELECT strftime('%Y-%m', DateTime) AS YearMonth,
       SUM(NoOfVehicles)           AS MonthlyVehicles,
       COUNT(*)                    AS Observations
FROM traffic
GROUP BY YearMonth
ORDER BY YearMonth;

-- ── Q5b: Yearly Vehicle Trend ────────────────────────────────
SELECT strftime('%Y', DateTime) AS Year,
       SUM(NoOfVehicles)        AS YearlyVehicles,
       COUNT(*)                 AS Observations
FROM traffic
GROUP BY Year
ORDER BY Year;

-- ── Q6: Congestion Level Distribution ────────────────────────
SELECT CongestionLevel,
       COUNT(*) AS Count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM traffic), 1) AS Percentage
FROM traffic
GROUP BY CongestionLevel
ORDER BY Count DESC;
-- High:30% · Moderate:26% · Low:44%

-- ── Q7: Locations with Highest High-Congestion ───────────────
SELECT Location, COUNT(*) AS HighCongestionCount
FROM traffic
WHERE CongestionLevel = 'High'
GROUP BY Location
ORDER BY HighCongestionCount DESC;

-- ── Q8: Locations with Most Low-Congestion ───────────────────
SELECT Location, COUNT(*) AS LowCongestionCount
FROM traffic
WHERE CongestionLevel = 'Low'
GROUP BY Location
ORDER BY LowCongestionCount DESC;

-- ── Q9: Peak Traffic Hours ───────────────────────────────────
SELECT Hour,
       SUM(NoOfVehicles)        AS TotalVehicles,
       ROUND(AVG(NoOfVehicles), 1) AS AvgVehicles,
       COUNT(*)                 AS Observations
FROM traffic
GROUP BY Hour
ORDER BY TotalVehicles DESC
LIMIT 10;
-- Peak: 20:00 (1,699) · 22:00 (1,641) · 16:00 (312.3 avg)

-- ── Q10: Junctions Consistently Heavy ────────────────────────
SELECT Location,
       SUM(CASE WHEN CongestionLevel = 'High' THEN 1 ELSE 0 END) AS HighCount,
       COUNT(*)                                                   AS TotalObs,
       ROUND(
           100.0 * SUM(CASE WHEN CongestionLevel = 'High' THEN 1 ELSE 0 END) / COUNT(*),
           1
       ) AS HighPct
FROM traffic
GROUP BY Location
HAVING HighCount > 0
ORDER BY HighPct DESC;
-- Charminar:45.5% · Miyapur:42.9% · Tolichowki:40.0%

-- ── Q11: Total Ambulance Detections ──────────────────────────
SELECT COUNT(*) AS TotalAmbulanceDetections
FROM traffic
WHERE AmbulanceDetection = 'Yes';
-- Result: 15

-- ── Q12: Locations with Ambulance Detections ─────────────────
SELECT DISTINCT Location
FROM traffic
WHERE AmbulanceDetection = 'Yes'
ORDER BY Location;

-- ── Q13: Ambulance Detections by Location ────────────────────
SELECT Location, COUNT(*) AS AmbulanceDetections
FROM traffic
WHERE AmbulanceDetection = 'Yes'
GROUP BY Location
ORDER BY AmbulanceDetections DESC;
-- Lakdikapul:3 · Abids/Ameerpet/Koti/Secunderabad:2 each

-- ── Q14: Ambulance vs Congestion Level ───────────────────────
SELECT CongestionLevel, COUNT(*) AS AmbulanceDetections
FROM traffic
WHERE AmbulanceDetection = 'Yes'
GROUP BY CongestionLevel
ORDER BY AmbulanceDetections DESC;
-- Low:7 · High:5 · Moderate:3

-- ── Q15: Ambulance in High Congestion (Critical) ─────────────
SELECT Location, COUNT(*) AS AmbulanceInHighCongestion
FROM traffic
WHERE AmbulanceDetection = 'Yes'
  AND CongestionLevel = 'High'
GROUP BY Location
ORDER BY AmbulanceInHighCongestion DESC;
-- Lakdikapul:2 — most critical

-- ── Q16: All Unique Locations ────────────────────────────────
SELECT DISTINCT Location
FROM traffic
ORDER BY Location;

-- ── Q17: Sensors per Location ────────────────────────────────
SELECT Location,
       GROUP_CONCAT(DISTINCT SensorID) AS SensorIDs,
       COUNT(DISTINCT SensorID)        AS SensorCount
FROM traffic
GROUP BY Location
ORDER BY Location;

-- ── Q18: Total Vehicles per Sensor ───────────────────────────
SELECT SensorID,
       SUM(NoOfVehicles)           AS TotalVehicles,
       COUNT(*)                    AS Observations,
       ROUND(AVG(NoOfVehicles), 1) AS AvgPerObs
FROM traffic
GROUP BY SensorID
ORDER BY TotalVehicles DESC;
-- SEN-008:2069 (highest) · SEN-006:1431 (lowest)

-- ── Q19: Sensor Extremes ─────────────────────────────────────
SELECT SensorID, SUM(NoOfVehicles) AS TotalVehicles, 'Highest' AS Rank
FROM traffic GROUP BY SensorID ORDER BY TotalVehicles DESC LIMIT 1
UNION ALL
SELECT SensorID, SUM(NoOfVehicles), 'Lowest'
FROM traffic GROUP BY SensorID ORDER BY TotalVehicles ASC  LIMIT 1;

-- ── Q20: Offline Sensor Readings ─────────────────────────────
SELECT SensorID,
       COUNT(*) AS OfflineReadings,
       ROUND(100.0 * COUNT(*) /
           (SELECT COUNT(*) FROM traffic t2 WHERE t2.SensorID = traffic.SensorID), 1
       ) AS OfflinePct
FROM traffic
WHERE SensorStatus = 'Offline'
GROUP BY SensorID
ORDER BY OfflineReadings DESC;
-- SEN-013: 3 offline (37.5%) — CRITICAL

-- ── Q21: Avg Speed by Location ───────────────────────────────
SELECT Location,
       ROUND(AVG(AvgSpeedMPH), 2) AS AvgSpeed_MPH,
       MIN(AvgSpeedMPH)           AS MinSpeed,
       MAX(AvgSpeedMPH)           AS MaxSpeed
FROM traffic
GROUP BY Location
ORDER BY AvgSpeed_MPH ASC;
-- Bahadurpura:28.8 (slowest) · Ameerpet:37.5 (fastest)

-- ── Q22: Accident Reports by Location ────────────────────────
SELECT Location, COUNT(*) AS AccidentCount
FROM traffic
WHERE IncidentType = 'Accident'
GROUP BY Location
ORDER BY AccidentCount DESC;
-- 5 accidents spread across 5 locations

-- ── Q23: Traffic Conditions by Year ──────────────────────────
SELECT strftime('%Y', DateTime) AS Year,
       CongestionLevel,
       COUNT(*)                    AS Count,
       SUM(NoOfVehicles)           AS TotalVehicles,
       ROUND(AVG(AvgSpeedMPH), 1)  AS AvgSpeed
FROM traffic
GROUP BY Year, CongestionLevel
ORDER BY Year, CongestionLevel;

-- ── Q24: Vehicle · Speed · Congestion Relationship ───────────
SELECT CongestionLevel,
       ROUND(AVG(NoOfVehicles), 1)   AS AvgVehicles,
       ROUND(AVG(AvgSpeedMPH), 1)    AS AvgSpeed_MPH,
       ROUND(AVG(TravelTimeMin), 1)  AS AvgTravelTime_Min,
       COUNT(*)                      AS Observations
FROM traffic
GROUP BY CongestionLevel
ORDER BY AvgSpeed_MPH DESC;
-- KEY: High congestion has LOWEST avg vehicles (194.6)
-- Congestion is speed-driven, not volume-driven
