# NYC Transit Asset Reliability

**[Explore the live Power BI report](https://app.powerbi.com/view?r=eyJrIjoiZTc1NjY2NGEtNDg3ZC00MGU5LTk1ZmQtZjQ2OTI3ZWEwY2M5IiwidCI6IjhjNzhjMTIyLWY3ODEtNDUwMC05YzJhLWY2NDVhNzYyODFmNSJ9)**

Aakanksha Bhondve · Power BI · BigQuery · SQL · Python · DAX

[Download PBIX](NYC_Transit_Asset_Reliability.pbix) · [View DAX](Measures.dax) · [SQL checks](audit.sql) · [BigQuery warehouse](bigquery) · [Cloud validation](bigquery/cloud-results.json)

**Where should an operations team focus its next review?** In November 2026, the network recorded 47 fewer unplanned outages than a year earlier, yet unavailable equipment hours grew 37.0%. Asset counts and hours of exposure changed too. Weighted availability fell from 96.99% to 96.21%, a decline of 0.79 percentage points using unrounded rates.


![Dashboard preview](Page1.png)

## BigQuery warehouse

Python prepares 85,171 monthly records for 702 assets across 185 stations. [BigQuery SQL](bigquery/warehouse.sql) builds a star schema and tests monthly inspection lists against later outages. The live report uses the embedded snapshot. The [separate BigQuery import project](bigquery/README.md) requires a Desktop refresh with your own Google Cloud credentials.

## Decision

Run two reviews. Identify recurring failures for inspection, then check extended downtime against maintenance records. In November, 70 of 697 assets accounted for 764 of 1,774 unplanned outages (43.07%) but only 14.29% of unavailable hours. Assets with no new unplanned outages accounted for 44.32% of unavailable hours. This dataset cannot distinguish carryover outages from planned work or assign lost hours to individual incidents.

* **Frequency** — data/InspectionQueue.csv ranks the top 70 by September–November unplanned outages. ES101 led with 75. HoursLost covers three months. RepeatFlag and Trapped refer to November, with RepeatFlag looking back across all three months.
* **Duration** — data/DowntimeReview.csv ranks November equipment hours lost, including scheduled downtime. Only 17 assets overlap the frequency list. Check reasons with station staff before dispatch. Neither queue replaces safety procedures or entrapment review.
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

## Open and validate

* **Mac or Windows** — Open Transit.html in a browser. Choose borough and equipment type, use the station search and switch queue sorting. Transit.pdf and the PNG files are browser exports. The web view uses Jan–Nov 2025 and 2026 with precomputed history flags.
* **Power BI Desktop on Windows** — Download and extract the repository, open MTA.pbip, then select Home → Refresh. The four import tables contain embedded CSV snapshots, so no path changes are needed. Confirm 96.21%, 1,774 unplanned outages and 18,759 unavailable hours. Check the asset combo chart and select a borough on page 3.  The report and web layouts differ.
* **Scope** — Power BI uses the full historical model. Page 1 compares Jan–Nov and shows the latest reported month in cards. Pages 2 and 3 focus on November. Titles and notes describe the default snapshot. Power BI uses network ranks for the Top 70 cards. The Pareto visual shows the leading 20 selected codes against selected outages. The browser view uses the top tenth of each selection and shows 12 codes in the chart. Power BI filter choices apply to the current page only. The footer text remains a network benchmark. The lower charts show monthly downtime, entrapment counts and peak hours lost per reporting asset. Unavailability equals 100% minus availability. The 12-month test is in the browser and audit files.
* **Model** — Reliability has 85,171 unique asset-months, 702 codes and 143 months. Date, Asset and Station filter the fact table through Date, Code and MRN respectively. See Measures.dax for 36 measures. Availability uses summed available hours divided by summed eligible hours. Five November records have no full-day exposure and contribute no weight. Repeat means at least one unplanned outage in each of three consecutive months. Months since major improvement is not equipment age. Missing values stay blank.
* **Audit** — Run python verify.py with pandas installed to check embedded data, SQLite results and layout bounds. Run python prepare.py from this directory with pandas and NumPy to rebuild core CSVs from the API, or supply a local raw export as an argument. Source revisions may trigger snapshot checks. Desktop refresh reloads the embedded snapshot only. Offline report, derived review exports and model require regeneration for a new reporting period.

[Official MTA data](https://data.ny.gov/Transportation/MTA-NYCT-Subway-Elevator-and-Escalator-Availabilit/rc78-7x78) · [Field definitions](https://data.ny.gov/api/views/rc78-7x78.json) · [CSV](https://data.ny.gov/api/v3/views/rc78-7x78/query.csv)

Independent analysis of public MTA data. No MTA endorsement is implied.

## Companion previews

These browser and PDF views illustrate the analysis separately from the live Power BI report.



![Preview 2](Page2.png)

![Preview 3](Page3.png)
