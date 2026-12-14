-- ==========================================
-- CITYPULSE OLAP ANALYSIS
-- ==========================================

-- 1. Check number of locations
SELECT COUNT(*) AS total_locations
FROM Dim_Location;


-- 2. Check total traffic records
SELECT COUNT(*) AS total_traffic_records
FROM Fact_Traffic_Flow;


-- 3. Check total emergency trips
SELECT COUNT(*) AS total_emergency_trips
FROM Fact_Emergency_Trip;