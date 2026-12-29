# NYC Transit Asset Reliability

**[Explore the live Power BI report](https://app.powerbi.com/view?r=eyJrIjoiZTc1NjY2NGEtNDg3ZC00MGU5LTk1ZmQtZjQ2OTI3ZWEwY2M5IiwidCI6IjhjNzhjMTIyLWY3ODEtNDUwMC05YzJhLWY2NDVhNzYyODFmNSJ9)**

Aakanksha Bhondve · Power BI · SQL · Python · DAX

**Where should an operations team focus its next review?** In November 2026, there were 47 fewer unplanned outages than a year earlier, yet unavailable equipment hours grew 37.0%. Asset counts and hours of exposure changed too. Weighted availability fell from 96.99% to 96.21%, a decline of 0.79 percentage points using unrounded rates.


## Decision

Run two reviews. Identify recurring failures for inspection, then check extended downtime against maintenance records. In November, 70 of 697 assets accounted for 764 of 1,774 unplanned outages (43.07%) but only 14.29% of unavailable hours. Assets with no new unplanned outages accounted for 44.32% of unavailable hours. This dataset cannot distinguish carryover outages from planned work or assign lost hours to individual incidents.

* **Frequency** — The inspection queue ranks the top 70 by September–November unplanned outages. ES101 led with 75. HoursLost covers three months. RepeatFlag and Trapped refer to November, with RepeatFlag looking back across all three months.
* **Duration** — The downtime review ranks November equipment hours lost, including scheduled downtime. Only 17 assets overlap the frequency list. Check reasons with station staff before dispatch. Neither queue replaces safety procedures or entrapment review.
* **Pilot** — Track unplanned outages per reporting asset and peak availability over the next three months. Record planned interventions and compare with similar nonpilot stations before attributing improvement.


## Would the shortlist have helped before month-end?

For each of 12 test months from December 2025 through November 2026, rank assets using only preceding months. Break ties by ascending equipment code. Take the first 70 and sum next-month outages. All 840 three-month selections had follow-up observations. No costs or prevented incidents are estimated.

|Prior months|Next-month unplanned outages captured|Share of 21,823|
|---|---:|---:|
|1|6,702|30.71%|
|3|6,874|31.50%|
|6|6,961|31.90%|

Six months led by 87 incidents over three months. Use the three-month list for a recent-quarter review, with six months as a sensitivity check. The 43.07% headline is a retrospective concentration measure. The November-only prior list captured 542 of 1,774 (30.55%). The report's prior-list card shows this single month.


## Where was peak service most affected?

Manhattan accounted for 3,840 of 5,734 lost peak hours. The Bronx had the lowest combined peak availability (94.98%). AM is 6–10 a.m. and PM is 3–7 p.m. Add hours before dividing. These are equipment hours, not passenger delays. A station MRN identifies a station within a complex. Geography is compared in tables and charts, without inferred coordinates.

## Methods

Source — [MTA Open Data](https://data.ny.gov/Transportation/MTA-NYCT-Subway-Elevator-and-Escalator-Availabilit/rc78-7x78). The model covers 85,171 asset-months across 702 equipment codes.
