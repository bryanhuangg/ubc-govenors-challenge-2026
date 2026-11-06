"""Two cross-checks on the Bank's output gap: BOS-implied gap and a Phillips-curve test on CPI-trim."""
import json,pandas as pd,numpy as np,statsmodels.api as sm,warnings; warnings.filterwarnings('ignore')
D=pd.read_csv('okun_panel.csv',index_col=0,parse_dates=True)
b=json.load(open('bos.json'))
rows={o['d']:{k:float(v['v']) for k,v in o.items() if k!='d' and v.get('v') not in (None,'')} for o in b['observations']}
B=pd.DataFrame(rows).T.sort_index(); B.index=pd.to_datetime(B.index)
D['cap']=B.CAPACITYSOME+B.CAPACITYSIGNIF; D['lsh']=B.LABSHORTYES
c=json.load(open('core.json'))
C=pd.DataFrame({o['d']:{k:float(v['v']) for k,v in o.items() if k!='d' and v.get('v') not in (None,'')} for o in c['observations']}).T
C.index=pd.to_datetime(C.index); C=C.resample('QS').mean(); D=D.join(C)
print('BOS-IMPLIED GAP (fit 2003-2019)')
for x in ['cap','lsh']:
    d=D[['gap',x]].loc['2003':'2019'].dropna(); m=sm.OLS(d.gap,sm.add_constant(d[x])).fit()
    for q in ['2026-01-01','2026-04-01']:
        print(' ',x,q,'value',D[x][q],'implied gap',round(m.params.const+m.params[x]*D[x][q],2),'R2',round(m.rsquared,2))
m0=sm.OLS(D.gap.loc['2003':'2019'],sm.add_constant(D.ur_15p.loc['2003':'2019'])).fit()
D['okun']=m0.params.const+m0.params.ur_15p*D.ur_15p
D['trim_f4']=D.CPI_TRIM.shift(-4)
print('PHILLIPS TEST: CPI-trim(t+4) on CPI-trim(t) and slack(t), HAC(4)')
for a,bb in [('2003','2019'),('2011-07','2019')]:
    for s in ['gap','okun','gap_rt']:
        d=D[['trim_f4','CPI_TRIM',s]].loc[a:bb].dropna()
        if len(d)<20: continue
        m=sm.OLS(d.trim_f4,sm.add_constant(d[['CPI_TRIM',s]])).fit(cov_type='HAC',cov_kwds={'maxlags':4})
        print(f'  {a}-{bb} {s}: n={int(m.nobs)} coef={m.params[s]:.3f} t={m.tvalues[s]:.2f} R2={m.rsquared:.3f}')
for s in ['gap','okun']:
    d=D[['trim_f4','CPI_TRIM',s]].loc['2003':'2019'].dropna(); m=sm.OLS(d.trim_f4,sm.add_constant(d[['CPI_TRIM',s]])).fit()
    t=D[['trim_f4','CPI_TRIM',s]].loc['2023':'2025-04'].dropna(); e=t.trim_f4-m.predict(sm.add_constant(t[['CPI_TRIM',s]]))
    print(f'  OOS 2023-25 {s}: n={len(t)} RMSE={np.sqrt((e**2).mean()):.2f} mean err={e.mean():.2f}')
