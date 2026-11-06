import pandas as pd, numpy as np, statsmodels.api as sm, warnings, os
warnings.filterwarnings('ignore')
D=pd.read_csv('okun_panel.csv',index_col=0,parse_dates=True)
# revisions by year
r=D[['gap','gap_rt']].dropna()
print('REVISION (current minus real-time) by year:'); print((r.gap-r.gap_rt).groupby(r.index.year).mean().round(2).to_dict())
print('mean revision 2011Q3-2019Q4', round((r.gap-r.gap_rt).loc[:'2019'].mean(),2), ' 2022-2025', round((r.gap-r.gap_rt).loc['2022':'2025'].mean(),2))
# real-time regression with HAC + prediction
d=D[['gap_rt','ur_15p']].loc['2011':'2019'].dropna()
h=sm.OLS(d.gap_rt,sm.add_constant(d.ur_15p)).fit(cov_type='HAC',cov_kwds={'maxlags':4})
for u in [D.ur_15p['2026-01-01'],D.ur_15p['2026-04-01']]:
    f=h.get_prediction(np.array([[1,u]])).summary_frame(alpha=0.32); print('RT implied',round(u,2),f[['mean','mean_ci_lower','mean_ci_upper']].round(2).values)
# UC model: time-varying intercept (random walk), fit 2003-2019
d=D[['gap','ur_15p']].loc['2003':'2019'].dropna()
uc=sm.tsa.UnobservedComponents(d.gap,level='llevel',exog=d[['ur_15p']]).fit(disp=False)
beta=uc.params['beta.ur_15p']; lev=uc.smoothed_state[0]; levf=uc.filtered_state[0]
ustar=-lev/beta; ustarf=-levf/beta
print('\nUC: beta',round(beta,3),'sigma2 level',round(uc.params['sigma2.level'],4),'sigma2 irregular',round(uc.params['sigma2.irregular'],4))
s=pd.Series(ustar,index=d.index); print(' smoothed u* 2003Q1,2008Q1,2012Q1,2016Q1,2019Q4:',[round(s[x],2) for x in ['2003-01-01','2008-01-01','2012-01-01','2016-01-01','2019-10-01']])
c19=levf[-1]; var19=uc.filtered_state_cov[0,0,-1]; q_var=uc.params['sigma2.level']
h_=25 # quarters 2019Q4->2026Q1
for nm,u in [('Q1',D.ur_15p['2026-01-01']),('Q2',D.ur_15p['2026-04-01'])]:
    m=c19+beta*u; sd=np.sqrt(var19+h_*q_var)
    print(f' UC implied {nm} (u*={-c19/beta:.2f} held from 2019Q4): {m:.2f}, 68% band [{m-sd:.2f},{m+sd:.2f}]')
# extend UC through 2026Q1 excluding 2020Q1-2021Q4 (set to NaN) -> what u* the data need
d2=D[['gap','ur_15p']].loc['2003':'2026-01-01'].copy(); d2.loc['2020':'2021','gap']=np.nan; d2=d2.dropna(subset=['ur_15p'])
uc2=sm.tsa.UnobservedComponents(d2.gap,level='llevel',exog=d2[['ur_15p']]).fit(disp=False)
s2=pd.Series(-uc2.smoothed_state[0]/uc2.params['beta.ur_15p'],index=d2.index)
print(' UC through 2026Q1: beta',round(uc2.params['beta.ur_15p'],2),'u* 2019Q4',round(s2['2019-10-01'],2),'2023Q1',round(s2['2023-01-01'],2),'2026Q1',round(s2['2026-01-01'],2))
# difference form with working-age population growth
P=pd.read_csv('../productivity_eda/data/raw/statcan_14100287__15plus_population.csv',parse_dates=['ref_period']).set_index('ref_period').value.resample('QS').mean()
y=np.log(D.gdp)*100; g4=y.diff(4); du4=D.ur_15p.diff(4); pg=(np.log(P)*100).diff(4)
dd=pd.concat([g4.rename('g'),du4.rename('du'),pg.rename('pg')],axis=1)
tr=dd.loc['2003':'2019'].dropna()
m=sm.OLS(tr.du,sm.add_constant(tr[['g','pg']])).fit(cov_type='HAC',cov_kwds={'maxlags':4})
print('\nDIFF FORM with pop growth: ',m.params.round(3).to_dict(),'HAC se',m.bse.round(3).to_dict(),'R2',round(m.rsquared,2))
for q in ['2024-04-01','2025-04-01','2025-10-01','2026-04-01']:
    q=pd.Timestamp(q); be=-(m.params.const+m.params.pg*pg[q])/m.params.g
    print(f'  {q.date()}: pop growth {pg[q]:.2f}, breakeven GDP growth {be:.2f}, actual {g4[q]:.2f}, du4 {du4[q]:.2f}, predicted du4 {m.params.const+m.params.g*g4[q]+m.params.pg*pg[q]:.2f}')
# per-capita version: du on (g - pg)
tr['gpc']=tr.g-tr.pg; m2=sm.OLS(tr.du,sm.add_constant(tr.gpc)).fit(cov_type='HAC',cov_kwds={'maxlags':4})
print(' per-capita form: slope',round(m2.params.gpc,3),'breakeven per-capita growth',round(-m2.params.const/m2.params.gpc,2),'R2',round(m2.rsquared,2))
# cumulative two-year check 2024Q2->2026Q2
a,b=pd.Timestamp('2024-04-01'),pd.Timestamp('2026-04-01')
G2=y[b]-y[a]; U2=D.ur_15p[b]-D.ur_15p[a]; P2=(np.log(P[b])-np.log(P[a]))*100
print(f'\n2024Q2->2026Q2: GDP +{G2:.2f}%, pop +{P2:.2f}%, u {U2:+.2f} pt; per-capita GDP {G2-P2:+.2f}%')
# implied gap change from Okun gap form: dGap = beta*dU (beta -1.06) vs Bank's gap change over same period
print(' Bank MPR gap 2024Q2', D.gap['2024-04-01'], '2026Q1', D.gap['2026-01-01'], ' u 2024Q2', round(D.ur_15p['2024-04-01'],2),' u 2026Q1', round(D.ur_15p['2026-01-01'],2))
# residual of baseline over time (wedge), averages by period
X=D[['gap','ur_15p']].dropna(); mb=sm.OLS(X.loc['2003':'2019'].gap,sm.add_constant(X.loc['2003':'2019'].ur_15p)).fit()
wedge=X.gap-(mb.params.const+mb.params.ur_15p*X.ur_15p)
print('\nWEDGE (actual - implied) period means:', {p:round(wedge.loc[a:b].mean(),2) for p,(a,b) in {'2003-08':('2003','2008'),'2009-12':('2009','2012'),'2013-16':('2013','2016'),'2017-19':('2017','2019'),'2022':('2022','2022'),'2023':('2023','2023'),'2024':('2024','2024'),'2025':('2025','2025'),'2026Q1':('2026','2026')}.items()})
print(' share of 2003-19 quarters with wedge below -1.9:', round((wedge.loc['2003':'2019']< -1.88).mean(),3), ' min wedge 2003-19', round(wedge.loc['2003':'2019'].min(),2), wedge.loc['2003':'2019'].idxmin().date())
wedge.to_csv('wedge.csv')
