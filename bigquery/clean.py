"""Export only source fields. BigQuery rebuilds all rankings and flags."""
import pandas as pd
from pathlib import Path
def build(source):
    def read(t): return pd.read_csv(Path(source)/(t+'.csv'))
    f=read('Reliability').iloc[:,:13].copy()
    assert len(f)==85171 and f.Code.nunique()==702 and f.Date.nunique()==143
    assert not f.duplicated(['Date','Code']).any()
    for p in ['Day','AM','PM']:
        assert f[p+'Lost'].between(0,f[p+'Hours']).all()
    x=f.merge(read('Asset'),on='Code',how='left',validate='m:1').merge(read('Station'),on='MRN',how='left',validate='m:1')
    assert x.drop(columns='MonthsSinceImprovement').notna().all().all()
    x.to_csv('mta_clean.csv',index=False,float_format='%.8f')
if __name__=='__main__':build('../data')
