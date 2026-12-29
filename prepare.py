"""Run with Python 3 + pandas in the project directory. Rebuilds audit CSVs only."""
import sys,pandas as pd,numpy as np
from pathlib import Path
root=Path('data');root.mkdir(exist_ok=True)
s=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'https://data.ny.gov/api/v3/views/rc78-7x78/query.csv',low_memory=False)
s.month=pd.to_datetime(s.month)
s=s[s.month<='2026-11-01'].copy()
assert not s.duplicated(['month','equipment_code']).any()
assert (s.total_outages==s.scheduled_outages+s.unscheduled_outages).all()
assert s.groupby('equipment_code').station_mrn.nunique().max()==1
p=s.pivot(index='equipment_code',columns='month',values='unscheduled_outages').sort_index()
assert len(p.columns)==143 and len(s)==85171
def export(n,v):v.to_csv(root/(n+'.csv'),index=False,float_format='%.8f')
a=s[['equipment_code','equipment_type']].drop_duplicates().set_axis(['Code','Type'],axis=1)
g=s[['station_mrn','borough','station_name','station_complex_name']].drop_duplicates().set_axis(['MRN','Borough','Station','Complex'],axis=1)
assert a.Code.is_unique and g.MRN.is_unique
export('Asset',a);export('Station',g)
d=pd.DataFrame({'Date':pd.date_range('2015-01-01','2026-12-31')})
d['Period']=d.Date.dt.strftime('%Y-%m');d['Year']=d.Date.dt.year;d['MonthNo']=d.Date.dt.month
export('Date',d)
f=s[['month','equipment_code','station_mrn','scheduled_outages','unscheduled_outages','entrapments','time_since_major_improvement']].copy().set_axis(['Date','Code','MRN','Planned','Failures','Trapped','MonthsSinceImprovement'],axis=1)
for key,pre in [('Day','_24_hour'),('AM','am_peak'),('PM','pm_peak')]:
 f[key+'Hours']=s[pre+'_total_hours'];f[key+'Lost']=(f[key+'Hours']-s[pre+'_hours_available']).clip(lower=0)
 assert (f[key+'Lost']<=f[key+'Hours']+.0001).all()
f=f.sort_values(['Date','Failures','Code'],ascending=[True,False,True])
f['NetworkRank']=f.groupby('Date').cumcount()+1
f['Cumulative']=f.groupby('Date').Failures.cumsum()/f.groupby('Date').Failures.transform('sum')
idx=pd.MultiIndex.from_frame(f[['Code','Date']])
def align(v):return v.stack().reindex(idx).to_numpy()
f['RepeatFlag']=align((p.fillna(0).gt(0).T.rolling(3).sum().T==3).astype(int))
f['LastThree']=align(p.fillna(0).T.rolling(3,min_periods=1).sum().T).astype(int)
out=[]
for n in [1,3,6]:
 scores=p.T.shift(1).rolling(n,min_periods=1).sum().T
 ranks=scores.rank(axis=0,method='first',ascending=False)
 if n==3:f['PriorList']=align((ranks<=70).astype(int))
 for dt in p.columns[-12:]:
  codes=ranks.index[ranks[dt]<=70]
  out.append([n,dt,len(codes),p.loc[codes,dt].count(),p.loc[codes,dt].sum(),p[dt].sum()])
export('Reliability',f)
b=pd.DataFrame(out,columns=['Lookback','TestMonth','Selected','Observed','Captured','AllOutages'])
export('Backtest',b)
z=f[f.Date==p.columns[-1]].merge(g)
assert (z.Failures.sum(),z.head(70).Failures.sum(),z.RepeatFlag.sum())==(1774,764,301)
export('InspectionQueue',f[f.Date>=p.columns[-3]].groupby('Code').agg(ThreeMonthOutages=('Failures','sum'),MonthsReported=('Date','count'),HoursLost=('DayLost','sum')).sort_values(['ThreeMonthOutages','Code'],ascending=[False,True]).head(70).reset_index().merge(z[['Code','Station','Borough','RepeatFlag','Trapped']]))
print(b.groupby('Lookback').sum(numeric_only=True))
print(z.head(70).DayLost.sum()/z.DayLost.sum(),z[z.Failures==0].DayLost.sum()/z.DayLost.sum(),z[z.DayHours==0].Failures.sum())
