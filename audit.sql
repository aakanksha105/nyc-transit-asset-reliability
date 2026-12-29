-- SQLite. Independently rank raw counts, ignoring the materialized rank columns.
WITH ranked AS (
 SELECT *, row_number() OVER (ORDER BY Failures DESC,Code) AS rn
 FROM Reliability WHERE Date='2026-11-01'
)
SELECT count(*) AS assets,sum(Failures) AS unplanned,
 sum(CASE WHEN rn<=70 THEN Failures END) AS top70,
 round(100.0*sum(CASE WHEN rn<=70 THEN DayLost END)/sum(DayLost),2) AS loss_share,
 round(100*(1-sum(DayLost)/sum(DayHours)),2) AS availability
FROM ranked;

-- Rank with prior observations only. Pool outage counts across test months.
WITH periods AS (SELECT DISTINCT Date AS m FROM Reliability WHERE Date>='2025-12-01'),
scores AS (
 SELECT m,Code,sum(Failures) AS score FROM periods JOIN Reliability
 ON Date>=date(m,'-3 months') AND Date<m GROUP BY m,Code
), ranked AS (
 SELECT *,row_number() OVER(PARTITION BY m ORDER BY score DESC,Code) AS rn FROM scores
)
SELECT count(*) AS observations,sum(CASE WHEN rn<=70 THEN Failures ELSE 0 END) AS captured,
sum(Failures) AS total FROM Reliability r LEFT JOIN ranked t ON t.Code=r.Code AND m=r.Date
WHERE r.Date>='2025-12-01';

SELECT Borough,round(sum(AMLost+PMLost),1) AS peak_lost,
round(100*(1-sum(AMLost+PMLost)/sum(AMHours+PMHours)),2) AS peak_pct,
round(100*(1-sum(DayLost)/sum(DayHours)),2) AS all_day_pct
FROM Reliability JOIN Station USING(MRN)
WHERE Date='2026-11-01' GROUP BY Borough ORDER BY peak_lost DESC;
