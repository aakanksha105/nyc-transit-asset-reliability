# NYC Transit reliability in BigQuery

The warehouse uses the [frozen snapshot](../data) from January 2015 through November 2026. Python checks the equipment-month keys, joins station and equipment attributes, and excludes precomputed rankings. [GoogleSQL](warehouse.sql) builds the fact table, three dimensions, monthly KPIs, historical rankings and a backtest. The [recorded BigQuery checks](cloud-results.json) cover 85,171 observations, 702 equipment codes and 185 stations.

## What the inspection list can tell us

Ranking assets after November ended identified 70 with 43.07% of unplanned outages and 14.29% of total unavailable hours. For advance planning, each month from December 2025 to November 2026 was scored using only earlier months. The three-month ranking captured 6,874 of 21,823 subsequent outages (31.50%). Six months captured 31.90%. Compare both with the [monthly results](../data/Backtest.csv). Track long downtime separately. Coverage measures historical concentration and cannot establish how many outages inspections would prevent.

## Reproduce the checks locally

From the bigquery directory in a full checkout, run the following in a Python virtual environment.

```sh
pip install pandas numpy duckdb sqlglot
python clean.py
python validate.py
```

This translates the SQL to DuckDB and compares five output tables against the snapshot.

## Deploy to your own Google Cloud project

Use an authenticated environment with Application Default Credentials, the BigQuery API enabled and permission to create datasets and run jobs. Queries and storage can incur charges. Replace YOUR_PROJECT_ID below. The loader requires a new US dataset named nyc_transit and stops if it already exists.

```sh
pip install google-cloud-bigquery pandas
python deploy.py YOUR_PROJECT_ID
python build_powerbi.py YOUR_PROJECT_ID
```

The original cloud run loaded the cleaned CSV via a private Drive staging table. The deployment script loads it directly from disk. It runs [checks.sql](checks.sql) after substituting the project ID. Confirm Passed is true.

## Power BI

Open [PowerBI/MTA.pbip](PowerBI/MTA.pbip) in Windows Power BI Desktop after setting the project ID above. Sign in with the Google account that can query the dataset and refresh. Confirm November 2026 shows 697 reporting assets, 1,774 unplanned outages and 96.21% availability. Save a separate PBIX. Desktop authentication and refresh for this variant still need verification. The [published dashboard](../README.md) uses the embedded snapshot. Neither version automatically ingests new months.
