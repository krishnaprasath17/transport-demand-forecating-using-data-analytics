"""Reproducible TransitIQ v2: official web-sourced data and time-ordered validation."""
from pathlib import Path
import json, re, calendar
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
P=Path(__file__).resolve().parent; D=P/'data'; O=P/'dist'
S={
 'annual':'https://chennaimetrorail.org/wp-content/uploads/2026/01/CMRL-18th-Annual-Report-2024-25-English.pdf#page=32',
 'early':'https://chennaimetrorail.org/wp-content/uploads/2024/08/CMRL-ANNUAL-REPORT-2022-23-ENGLISH-1-1.pdf#page=32',
 'media':'https://ta.chennaimetrorail.org/wp-content/uploads/sites/2/2026/11/Media-wise-Ridership-details_April_2023-to-October_2026new.pdf',
 'nov':'https://chennaimetrorail.org/wp-content/uploads/2026/12/Press-Release-01.12.2026-English-1.pdf',
 'mtc':'https://mtcbus.tn.gov.in/Home/performance',
 'mtc_original':'https://www.data.opencity.in/dataset/chennai-mtc-performance-data/resource/0c917fe2-aaef-4873-95f3-4da9e50620f3',
 'depot':'https://mtcbus.tn.gov.in/Home/fleet_scheduled_services',
 'yellow':'https://chennaimetrorail.org/wp-content/uploads/2026/11/Sep-Oct-2026-Newsletter-Final.pdf#page=8',
}
older=[18.45,2.64,3.56,18.46,22.76,26.86,30.14,29.27,39.78,25.20,31.87,44.69,45.44,49.43,52.72,53.17,56.67,60.90,61.56,62.66,64.58,66.05,63.70,70.15]
rows=[dict(month=d.strftime('%Y-%m'),trips=round(v*1e5),qr=None,ncmc=None,closed=None,precision='rounded to 0.01 lakh',source=S['early']) for d,v in zip(pd.date_range('2021-04-01',periods=24,freq='MS'),older)]
def num(v): return int(str(v).replace(',','')) if str(v) not in ('-','nan') else 0
m=pd.read_csv(D/'metro.csv',dtype=str)
for _,r in m.iterrows():
 d=pd.to_datetime(r.iloc[0],format='%b-%y')
 c,q,n=map(num,[r.iloc[1],r.iloc[3],r.iloc[5]])
 t=num(r.iloc[7]); assert c+q+n==t
 rows.append(dict(month=d.strftime('%Y-%m'),trips=t,qr=q,ncmc=n,closed=c,precision='reported count',source='User CSV; '+S['media']))
for month,q,n,t in [('2026-07',5036270,5592656,10628926),('2026-08',5119902,5284196,10404098),('2026-09',4831193,5195408,10026601),('2026-10',5617690,5205718,10823408),('2026-11',None,4972840,10252959)]:
 if q is not None: assert q+n==t
 rows.append(dict(month=month,trips=t,qr=q,ncmc=n,closed=0 if q is not None else None,precision='reported count',source=S['nov' if q is None else 'media']))
df=pd.DataFrame(rows)
assert len(df)==68 and list(df.month)==[d.strftime('%Y-%m') for d in pd.date_range('2021-04-01','2026-11-01',freq='MS')]
annual=[dict(year=f'{y}-{str(y+1)[-2:]}',trips=round(v*1e5),precision='rounded to 0.01 lakh',source=S['annual']) for y,v in zip(range(2015,2025),[31.9,39.87,85.05,183.64,336.53,93.51,293.68,707.09,971.38,1061.38])]
bus=pd.read_csv(D/'bus.csv',index_col='Item').drop(columns='Sl No.').T
metrics=list(bus.columns); b=[dict(year=k,passengers_per_day=round(float(row['PASSENGER/DAY (IN LAKHS)'])*100000),status='completed FY',values={c:float(row[c]) for c in metrics},source=S['mtc_original']) for k,row in bus.iterrows()]
interim=dict(year='2026-27',passengers_per_day=3488000,status='April–November 2026 interim; not training data',values=dict(zip(metrics,[4304,4.62,366,3988,2143.17,251,84.57,89.30,68.59,23,0.001,0.46,274078,34.88,5.01])),source=S['mtc'])
dep=pd.read_csv(D/'depot.csv')
assert len(dep)==35 and dep.fleet.sum()==4304 and dep.scheduled.sum()==3985
dep['scheduled_share_pct']=(100*dep.scheduled/dep.fleet).round(2)
depot=dep.to_dict('records')
# Recent exact/rounded data, excluding lockdown-era Apr–Dec 2021 from fitting.
train=df[df.month>='2022-01'].reset_index(drop=True)
dates=pd.date_range('2022-01-01', '2028-12-01',freq='MS')
days=dates.days_in_month.to_numpy()
y=train.trips.to_numpy(float)
names=['Seasonal naive','Recent daily mean','Damped seasonal growth','Seasonal ridge (all post-2021)','Seasonal ridge (latest 30m)']
def predict(v,h):
 n=len(v); daily=v/days[:n]; f=np.arange(n,n+h); last=daily[-12:]; years=(f-n)//12+1
 ratio=np.mean(daily[-6:])/np.mean(daily[-18:-12]); growth=np.clip(ratio,0.94,1.18)
 dailymean=np.mean(daily[-3:])
 def ridge(w):
  t=np.arange(n); X=lambda t:np.column_stack([t/12,np.eye(12)[t%12]])
  start=max(0,n-w); reg=Ridge(alpha=1).fit(X(t[start:]),daily[start:])
  return reg.predict(X(f))
 return np.maximum(0,np.array([last[(f-n)%12],np.repeat(dailymean,h),last[(f-n)%12]*growth**(0.7*years),ridge(n),ridge(30)])*days[f])
def score(a,p):
 e=np.asarray(a)-p
 return dict(mae=round(float(np.mean(abs(e)))),rmse=round(float(np.sqrt(np.mean(e**2)))),mape=round(float(100*np.mean(abs(e/a))),2))
cut=len(y)-6
orig=list(range(30,cut-12+1))
pred=np.stack([predict(y[:i],12) for i in orig],axis=1)
truth=np.stack([y[i:i+12] for i in orig])
best=int(np.argmin(np.mean(abs(pred-truth),axis=(1,2))))
hold=predict(y[:cut],6)
models=[dict(name=n,validation=score(truth,pred[i]),test=score(y[cut:],hold[i])) for i,n in enumerate(names)]
final=predict(y,len(dates)-len(y))[best]
err=np.abs(pred[best]-truth)
radius=np.quantile(err,.9,axis=0)
future=[dict(month=d.strftime('%Y-%m'),trips=round(v),low=max(0,round(v-radius[min(i,11)]*max(1,((i+1)/12)**.5))),high=round(v+radius[min(i,11)]*max(1,((i+1)/12)**.5)),status='nowcast (incomplete month)' if i==0 else 'forecast') for i,(d,v) in enumerate(zip(dates[len(y):],final))]
holdout=[dict(month=d.strftime('%Y-%m'),actual=int(a),predicted=round(p)) for d,a,p in zip(dates[cut:len(y)],y[cut:],hold[best])]
prior=[10612213,10571379,10425755,10315127,9899736]
retro=[dict(month=r['month'],actual=r['trips'],predicted=p) for r,p in zip(rows[-5:],prior)]
bvals=np.array([r['passengers_per_day'] for r in b]); delta=np.median(np.diff(bvals)[-3:])
busfuture=[dict(year=f'{2026+i}-{str(2027+i)[-2:]}',passengers_per_day=round(bvals[-1]+delta*(i+1)),status='full FY planning scenario') for i in range(3)]
btest=[dict(year=b[i]['year'],actual=int(bvals[i]),predicted=int(bvals[i-1]+np.median(np.diff(bvals[:i])[-3:]))) for i in range(4,len(b))]
yearly=[]
for year in [2024,2025,2026,2027,2028]:
 a=sum(r['trips'] for r in rows if r['month'].startswith(str(year))); f=sum(r['trips'] for r in future if r['month'].startswith(str(year)))
 yearly.append(dict(year=year,actual=a,forecast=f,total=a+f,status='actual' if f==0 else ('actual + Dec nowcast' if a else 'forecast')))
payload=dict(as_of='2026-12-28',sources=S,metro=rows,metro_annual=annual,models=models,best=best,folds=len(orig),holdout=holdout,retro=retro,retro_score=score(np.array([x['actual'] for x in retro]),np.array(prior)),future=future,yearly=yearly,bus=b,bus_interim=interim,bus_future=busfuture,bus_test=btest,depot=depot,notes=['Historic 2021–23 annual-report charts rounded to 0.01 lakh; ticket mix unavailable before Apr 2023.','November ticket split incomplete; QR and closed loop not imputed.','Metro forecasts use total network trends; route expansions and structural changes may affect results.','October 2026 Yellow Line opening is an unmodeled network change.','Metro and bus measures have different units/periods; do not sum.','Bus interim is not a full-year actual; forecasts are scenarios, given short history.','MTC reports 3,988 scheduled services systemwide, but 35 depot rows sum to 3,985 (Ayanavaram subtotal differs by three). Preserve the source discrepancy; do not impute.','Error bands describe historical validation errors; extrapolated after 12 months, not calibrated confidence intervals.'])
def export(name,records):
 pd.DataFrame(records).to_csv(O/name,index=False)
export('metro_monthly.csv',rows);export('metro_forecast.csv',future);export('metro_annual.csv',annual);export('metro_holdout.csv',holdout);export('metro_retro.csv',retro);export('model_comparison.csv',[dict(model=x['name'],**{'cv_'+k:v for k,v in x['validation'].items()},**{'test_'+k:v for k,v in x['test'].items()}) for x in models]);export('bus_annual.csv',[dict(year=r['year'],status=r['status'],**r['values'],source=r['source']) for r in b+[interim]]);export('bus_forecast.csv',busfuture);export('bus_depots.csv',depot);export('calendar_years.csv',yearly)
(O/'results.json').write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False),encoding='utf-8');(O/'results.js').write_text('const DATA='+json.dumps(payload,ensure_ascii=False,allow_nan=False)+';',encoding='utf-8')
print('Selected:',names[best],models[best], 'Folds',len(orig),'Yearly',yearly,'Bus',busfuture)
