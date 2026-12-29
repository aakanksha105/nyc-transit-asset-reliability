import duckdb,sqlglot,pandas as pd,numpy as np
from pathlib import Path
db=duckdb.connect()
db.execute("CREATE TABLE clean_asset_month AS SELECT * FROM read_csv_auto('mta_clean.csv',sample_size=-1)")
sql=Path('warehouse.sql').read_text().replace('PROJECT_ID.nyc_transit.','')
for s in sqlglot.parse(sql,read='bigquery'):
    q=s.sql(dialect='duckdb')
    try:db.execute(q)
    except:print(q);raise
for orig,t,sort in [('Reliability','fact_reliability',['Date','Code']),('Backtest','backtest',['Lookback','TestMonth']),('Date','dim_date',['Date']),('Asset','dim_asset',['Code']),('Station','dim_station',['MRN'])]:
    v=db.table(t).df()
    ref=pd.read_csv('../data/'+orig+'.csv')
    for c in ['Date','TestMonth']:
        if c in v:v[c]=v[c].astype(str).str[:10]
    pd.testing.assert_frame_equal(v.sort_values(sort).reset_index(drop=True),ref.sort_values(sort).reset_index(drop=True),check_dtype=False,atol=1e-8,rtol=1e-9)
    print(orig,len(v),'matched')
print(db.sql('select * from monthly_kpis order by Date desc limit 1').df().to_string(index=False))
q=sqlglot.transpile(Path('checks.sql').read_text().replace('PROJECT_ID.nyc_transit.',''),read='bigquery',write='duckdb')[0]
assert db.sql(q).fetchall()[0][-1]
print('Checks passed (DuckDB translation)')
