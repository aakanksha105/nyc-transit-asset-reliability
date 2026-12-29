-- GoogleSQL. Each run creates new objects and never replaces existing tables.
CREATE TABLE `PROJECT_ID.nyc_transit.dim_asset` AS
SELECT DISTINCT Code, Type FROM `PROJECT_ID.nyc_transit.clean_asset_month`;

CREATE TABLE `PROJECT_ID.nyc_transit.dim_station` AS
SELECT DISTINCT MRN, Borough, Station, Complex FROM `PROJECT_ID.nyc_transit.clean_asset_month`;

CREATE TABLE `PROJECT_ID.nyc_transit.dim_date` AS
SELECT d AS Date, FORMAT_DATE('%Y-%m',d) AS Period, EXTRACT(YEAR FROM d) AS Year, EXTRACT(MONTH FROM d) AS MonthNo
FROM UNNEST(GENERATE_DATE_ARRAY(DATE '2015-01-01', DATE '2026-12-31')) d;

-- Use full calendar months, not three preceding rows. Rank only on prior observations.
CREATE TABLE `PROJECT_ID.nyc_transit.priority_history` AS
WITH months AS (SELECT DISTINCT Date AS TestMonth FROM `PROJECT_ID.nyc_transit.clean_asset_month`),
scores AS (
 SELECT TestMonth,Lookback,Code,SUM(Failures) AS PreviousOutages
 FROM months CROSS JOIN UNNEST([1,3,6]) AS Lookback
 JOIN `PROJECT_ID.nyc_transit.clean_asset_month` ON Date < TestMonth
 AND DATE_DIFF(TestMonth,Date,MONTH) BETWEEN 1 AND Lookback
 GROUP BY TestMonth,Lookback,Code
)
SELECT *, ROW_NUMBER() OVER(PARTITION BY TestMonth,Lookback ORDER BY PreviousOutages DESC, Code) AS PriorityRank
FROM scores;

CREATE TABLE `PROJECT_ID.nyc_transit.fact_reliability` AS
WITH metrics AS (
 SELECT Date,Code,MRN,Planned,Failures,Trapped,MonthsSinceImprovement,DayHours,DayLost,AMHours,AMLost,PMHours,PMLost,
 ROW_NUMBER() OVER(PARTITION BY Date ORDER BY Failures DESC,Code) AS NetworkRank,
 SAFE_DIVIDE(SUM(Failures) OVER(PARTITION BY Date ORDER BY Failures DESC,Code ROWS UNBOUNDED PRECEDING),
 SUM(Failures) OVER(PARTITION BY Date)) AS Cumulative,
 IF(COUNTIF(Failures>0) OVER w=3,1,0) AS RepeatFlag,
 SUM(Failures) OVER w AS LastThree
 FROM `PROJECT_ID.nyc_transit.clean_asset_month`
 WINDOW w AS (PARTITION BY Code ORDER BY EXTRACT(YEAR FROM Date)*12+EXTRACT(MONTH FROM Date) RANGE BETWEEN 2 PRECEDING AND CURRENT ROW)
)
SELECT m.*, IF(h.PriorityRank<=70,1,0) AS PriorList
FROM metrics m LEFT JOIN `PROJECT_ID.nyc_transit.priority_history` h
ON h.TestMonth=m.Date AND h.Code=m.Code AND h.Lookback=3;

CREATE TABLE `PROJECT_ID.nyc_transit.monthly_kpis` AS
SELECT Date,COUNT(*) AS Assets,SUM(Failures) AS Unplanned,SUM(Planned) AS Scheduled,
 SUM(Trapped) AS Entrapments, SUM(DayLost) AS HoursLost,
 SAFE_DIVIDE(SUM(DayHours-DayLost),SUM(DayHours)) AS Availability,
 SAFE_DIVIDE(SUM(AMHours+PMHours-AMLost-PMLost),SUM(AMHours+PMHours)) AS PeakAvailability,
 SUM(RepeatFlag) AS RepeatAssets, SUM(IF(NetworkRank<=70,Failures,0)) AS Top70Outages,
 SAFE_DIVIDE(SUM(IF(NetworkRank<=70,Failures,0)),SUM(Failures)) AS Top70Share,
 SAFE_DIVIDE(SUM(IF(NetworkRank<=70,DayLost,0)),SUM(DayLost)) AS Top70DowntimeShare
FROM `PROJECT_ID.nyc_transit.fact_reliability` GROUP BY Date;

CREATE TABLE `PROJECT_ID.nyc_transit.backtest` AS
SELECT h.Lookback,h.TestMonth,COUNT(*) AS Selected, COUNT(f.Code) AS Observed,
 SUM(COALESCE(f.Failures,0)) AS Captured,MAX(k.Unplanned) AS AllOutages
FROM `PROJECT_ID.nyc_transit.priority_history` h
LEFT JOIN `PROJECT_ID.nyc_transit.fact_reliability` f ON f.Code=h.Code AND f.Date=h.TestMonth
JOIN `PROJECT_ID.nyc_transit.monthly_kpis` k ON k.Date=h.TestMonth
WHERE h.PriorityRank<=70 AND h.TestMonth BETWEEN DATE '2025-12-01' AND DATE '2026-11-01'
GROUP BY h.Lookback,h.TestMonth;
