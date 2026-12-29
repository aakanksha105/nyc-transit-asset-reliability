"""Load the frozen MTA snapshot and create a new, isolated BigQuery dataset."""
from google.cloud import bigquery
import re,sys,json
from pathlib import Path
from clean import build

def run(project):
    if not re.fullmatch(r'[a-z][a-z0-9-]{4,28}[a-z0-9]',project):raise ValueError('Check Google Cloud project ID')
    build('../data')
    client=bigquery.Client(project=project,location='US')
    ds=project+'.nyc_transit'
    dataset=bigquery.Dataset(ds)
    dataset.location='US'
    dataset.description='NYCT elevator and escalator reliability | January 2015 to November 2026'
    client.create_dataset(dataset,exists_ok=False)
    cols=Path('mta_clean.csv').open().readline().strip().split(',')
    schema=[bigquery.SchemaField(k,'STRING' if k in ['Code','Type','Station','Complex','Borough'] else 'DATE' if k=='Date' else 'INTEGER' if k in ['MRN','Planned','Failures','Trapped'] else 'FLOAT') for k in cols]
    config=bigquery.LoadJobConfig(source_format='CSV',skip_leading_rows=1,schema=schema,write_disposition='WRITE_EMPTY')
    with open('mta_clean.csv','rb') as f:
        client.load_table_from_file(f,ds+'.clean_asset_month',job_config=config).result()
    def query(q):
        return client.query(q,job_config=bigquery.QueryJobConfig(maximum_bytes_billed=200000000)).result()
    for sql in Path('warehouse.sql').read_text().replace('PROJECT_ID',project).split(';'):
        if sql.strip():query(sql)
    checks=Path('checks.sql').read_text().replace('PROJECT_ID',project)
    record=dict(next(iter(query(checks))))
    assert record['Passed'],record
    print(record)
    Path('validation.json').write_text(json.dumps(record,indent=2,default=str))
if __name__=='__main__':run(sys.argv[1])
