from pathlib import Path
import sys,json,re
pr=sys.argv[1] if len(sys.argv)>1 else 'replace-with-project-id'
assert re.fullmatch('[a-z][a-z0-9-]{4,28}[a-z0-9]',pr)
f=Path('PowerBI/MTA.SemanticModel/model.bim')
m=json.loads(f.read_text())
m['model']['expressions']=[dict(name='CloudProject',kind='m',expression='"'+pr+'" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]')]
for t in m['model']['tables']:
 table={'Date':'dim_date','Station':'dim_station','Asset':'dim_asset','Reliability':'fact_reliability'}[t['name']]
 expr='''let
    Source = GoogleBigQuery.Database([BillingProject=CloudProject, UseStorageApi=false]),
    Project = Source{[Name=CloudProject]}[Data],
    Dataset = Project{[Name="nyc_transit", Kind="Schema"]}[Data],
    Imported = Dataset{[Name="'''+table+'''", Kind="Table"]}[Data]'''
 if t['name'] in ['Reliability','Date']:expr+=',\n    Typed = Table.TransformColumnTypes(Imported, {{"Date", type date}})\nin Typed'
 else:expr+='\nin Imported'
 t['partitions'][0]['source']['expression']=expr
f.write_text(json.dumps(m,indent=2))
