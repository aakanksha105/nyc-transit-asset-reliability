WITH summary AS (
SELECT (SELECT COUNT(*) FROM `PROJECT_ID.nyc_transit.fact_reliability`) AS RowCount,
 (SELECT COUNT(*) FROM `PROJECT_ID.nyc_transit.dim_asset`) AS AssetCount,
 (SELECT COUNT(*) FROM `PROJECT_ID.nyc_transit.dim_station`) AS StationCount,
 (SELECT SUM(Captured) FROM `PROJECT_ID.nyc_transit.backtest` WHERE Lookback=3) AS Captured,
 (SELECT SUM(AllOutages) FROM `PROJECT_ID.nyc_transit.backtest` WHERE Lookback=3) AS TestOutages,
 Unplanned,Top70Outages,ROUND(100*Availability,2) AS AvailabilityPct,ROUND(100*Top70Share,2) AS OutagePct,ROUND(100*Top70DowntimeShare,2) AS DowntimePct
FROM `PROJECT_ID.nyc_transit.monthly_kpis` WHERE Date=DATE '2026-11-01')
SELECT *, RowCount=85171 AND AssetCount=702 AND StationCount=185 AND Captured=6874 AND TestOutages=21823 AND Unplanned=1774 AND Top70Outages=764 AND AvailabilityPct=96.21 AND OutagePct=43.07 AND DowntimePct=14.29 AS Passed
FROM summary
