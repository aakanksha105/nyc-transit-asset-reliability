from pathlib import Path
import pandas as pd,sqlite3,json,gzip,base64,re,itertools
root=Path(__file__).resolve().parent
db=sqlite3.connect(':memory:')
model=json.loads((root/'MTA.SemanticModel/model.bim').read_text())['model']
for table in model['tables']:
 n=table['name'];p=root/'data'/(n+'.csv')
 e=table['partitions'][0]['source']['expression']
 assert gzip.decompress(base64.b64decode(''.join(re.findall('"([a-zA-Z0-9+/=]{16,})"',e))))==p.read_bytes()
 pd.read_csv(p).to_sql(n,db,index=False)
db.execute('create index datecode on Reliability(Date, Code)')
for i,q in enumerate((root/'audit.sql').read_text().split(';')):
 if not q.strip():continue
 r=db.execute(q).fetchall();print(r)
 if i==0: assert r[0]==(697,1774,764,14.29,96.21)
 if i==1: assert r[0][1:]==(6874,21823)
for p in (root/'MTA.Report/definition/pages').glob('*/page.json'):
 boxes=[json.loads(f.read_text())['position'] for f in p.parent.glob('visuals/*/visual.json')]
 for a in boxes:assert a['x']+a['width']<=1440 and a['y']+a['height']<=900
 for a,b in itertools.combinations(boxes,2):assert any(a[k]+a[w]<=b[k] or b[k]+b[w]<=a[k] for k,w in [('x','width'),('y','height')])
print('CSV, SQL and layout checks passed')
