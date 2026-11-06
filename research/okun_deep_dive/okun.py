import pandas as pd, numpy as np, statsmodels.api as sm, json, warnings
warnings.filterwarnings('ignore')
from statsmodels.stats.stattools import durbin_watson
L=pd.read_csv('lfs_age.csv',index_col=0,parse_dates=True)
G=pd.read_csv('gaps.csv',index_col=0,parse_dates=True)
gdp=pd.read_csv('../productivity_eda/data/raw/statcan_36100104__real_gdp.csv',parse_dates=['ref_period']).set_index('ref_period').value
Q=L.resample('QS').mean()
# age-fixed unemployment rate: hold 2003-2019 average labour-force shares
ages=['1524','2554','55p']
sh=Q[[f'lf_{a}' for a in ages]].div(Q.lf_15p,axis=0)
w=sh.loc['2003':'2019'].mean(); w.index=ages
Q['ur_fix']=sum(w[a]*Q[f'ur_{a}'] for a in ages)
D=pd.concat([G,Q[['ur_15p','ur_2554','ur_fix']],gdp.rename('gdp')],axis=1)
D=D.rename(columns={'INDINF_OUTGAPMPR_Q':'gap','INDINF_OUTGAPI_Q':'gap_i','INDINF_OUTGAPM_Q':'gap_m','INDINF_OUTGAPR_Q':'gap_rt','INDINF_LMI_Q':'lmi'})
D['gap_avg']=D[['gap','gap_i','gap_m']].mean(axis=1)
out={}
def fit(y,x,a='2003',b='2019',df=D,extra=None):
    d=df[[y,x]+([extra] if extra else [])].loc[a:b].dropna()
    X=sm.add_constant(d[[x]+([extra] if extra else [])])
    m=sm.OLS(d[y],X).fit(); h=sm.OLS(d[y],X).fit(cov_type='HAC',cov_kwds={'maxlags':4})
    return m,h,d
def implied(m,u,x='u'):
    return m.params['const']+m.params[x]*u
print('weights',w.round(3).to_dict())
print('age-fixed vs actual u: 2026Q2', round(Q.ur_fix['2026-04-01'],2), round(Q.ur_15p['2026-04-01'],2), '2003-19 means', round(Q.ur_fix['2003':'2019'].mean(),2), round(Q.ur_15p['2003':'2019'].mean(),2))
print('LF shares now', sh.iloc[-1].round(3).to_dict(), '2003-19', w.round(3).to_dict())
uQ1=Q.ur_15p['2026-01-01']; uQ2=Q.ur_15p['2026-04-01']; uQ3=Q.ur_15p['2026-07-01']
print('u Q1 Q2 Q3', round(uQ1,3), round(uQ2,3), round(uQ3,3))
# 1 baseline
m,h,d=fit('gap','ur_15p')
b,c=m.params['ur_15p'],m.params['const']
print('\nBASELINE gap~u15 2003-19: n',int(m.nobs),'beta',round(b,3),'const',round(c,3),'u*',round(-c/b,2),'R2',round(m.rsquared,3),'DW',round(durbin_watson(m.resid),2))
print('  se OLS',round(m.bse['ur_15p'],3),'se HAC',round(h.bse['ur_15p'],3))
for nm,u in [('Q1',uQ1),('Q2',uQ2),('Q3',uQ3)]:
    pr=h.get_prediction(np.array([[1,u]])).summary_frame(alpha=0.32)
    pr95=h.get_prediction(np.array([[1,u]])).summary_frame(alpha=0.05)
    print(f'  implied {nm} u={u:.2f}: {pr["mean"].iloc[0]:.2f}  68% mean CI [{pr.mean_ci_lower.iloc[0]:.2f},{pr.mean_ci_upper.iloc[0]:.2f}]  95% obs PI [{pr95.obs_ci_lower.iloc[0]:.2f},{pr95.obs_ci_upper.iloc[0]:.2f}]')
print('  resid sd',round(np.std(m.resid,ddof=2),2), 'resid AR1', round(np.corrcoef(m.resid[1:],m.resid[:-1])[0,1],2))
# bootstrap u* (moving block)
rng=np.random.default_rng(1); us=[]; ys=d.gap.values; xs=d.ur_15p.values; n=len(ys); B=8
for _ in range(4000):
    idx=np.concatenate([np.arange(s,s+B) for s in rng.integers(0,n-B,size=n//B+1)])[:n]
    bb=np.polyfit(xs[idx],ys[idx],1); us.append(-bb[1]/bb[0])
print('  u* block-bootstrap 68%',np.percentile(us,[16,50,84]).round(2),'95%',np.percentile(us,[2.5,97.5]).round(2))
# 2 reverse regression
mr=sm.OLS(d.ur_15p,sm.add_constant(d.gap)).fit()
ustar_r=mr.params['const']; slope_r=mr.params['gap']
print('\nREVERSE u~gap: u at zero gap',round(ustar_r,2),'slope',round(slope_r,3),'-> implied gap Q1',round((uQ1-ustar_r)/slope_r,2), 'Q2',round((uQ2-ustar_r)/slope_r,2))
# orthogonal-ish: geometric mean slope
gm=-np.sqrt(np.var(d.gap)/np.var(d.ur_15p)); cg=d.gap.mean()-gm*d.ur_15p.mean()
print('GEOMETRIC MEAN slope',round(gm,3),'u*',round(-cg/gm,2),'implied Q1',round(cg+gm*uQ1,2))
# 3 window sensitivity
print('\nWINDOWS (gap~u15)')
for a,bnd in [('1990','2019'),('1995','2019'),('2000','2019'),('2003','2019'),('2003','2008'),('2009','2019'),('2010','2019'),('2012','2019'),('2015','2019')]:
    mm,_,dd=fit('gap','ur_15p',a,bnd)
    print(f'  {a}-{bnd}: n={int(mm.nobs)} beta={mm.params.ur_15p:.2f} u*={-mm.params.const/mm.params.ur_15p:.2f} R2={mm.rsquared:.2f} implied Q1={implied(mm,uQ1,"ur_15p"):.2f}')
# chow 2010
m1,_,_=fit('gap','ur_15p','2003','2009'); m2,_,_=fit('gap','ur_15p','2010','2019')
rss=m.ssr; k=2; F=((rss-(m1.ssr+m2.ssr))/k)/((m1.ssr+m2.ssr)/(m.nobs-2*k))
from scipy import stats
print('  Chow 2010 F',round(F,2),'p',round(1-stats.f.cdf(F,k,m.nobs-2*k),4))
# 4 out of sample
mo,_,_=fit('gap','ur_15p','2003','2012'); t=D.loc['2013':'2019',['gap','ur_15p']].dropna()
pe=t.gap-implied(mo,t.ur_15p,'ur_15p'); print('\nOOS fit 03-12 predict 13-19: RMSE',round(np.sqrt((pe**2).mean()),2),'mean err',round(pe.mean(),2),' naive mean RMSE',round(np.sqrt(((t.gap-D.gap['2003':'2012'].mean())**2).mean()),2))
# 5 alternatives: core age, age-fixed, LMI
print('\nALTERNATIVE LABOUR MEASURES (dep: MPR gap, 2003-19)')
for x,now in [('ur_15p',None),('ur_2554',None),('ur_fix',None),('lmi',None)]:
    mm,hh,dd=fit('gap',x)
    last=D[x].dropna(); 
    q1=D[x]['2026-01-01']; q2=D[x].get(pd.Timestamp('2026-04-01'),np.nan)
    print(f'  {x}: beta={mm.params[x]:.2f} (HAC se {hh.bse[x]:.2f}) x*={-mm.params.const/mm.params[x]:.2f} R2={mm.rsquared:.2f} x_Q1={q1:.2f} implied Q1={implied(mm,q1,x):.2f} x_Q2={q2:.2f} implied Q2={implied(mm,q2,x):.2f}')
# 6 alternative gaps
print('\nALTERNATIVE GAP MEASURES (x: u15, 2003-19)')
for y in ['gap','gap_i','gap_m','gap_avg']:
    mm,_,_=fit(y,'ur_15p'); print(f'  {y}: beta={mm.params.ur_15p:.2f} u*={-mm.params.const/mm.params.ur_15p:.2f} R2={mm.rsquared:.2f} implied Q1={implied(mm,uQ1,"ur_15p"):.2f} actual Q1={D[y]["2026-01-01"]:.2f}')
mm,_,_=fit('gap_rt','ur_15p','2011','2019'); print(f'  real-time gap 2011Q3-19: n={int(mm.nobs)} beta={mm.params.ur_15p:.2f} u*={-mm.params.const/mm.params.ur_15p:.2f} R2={mm.rsquared:.2f} implied Q1={implied(mm,uQ1,"ur_15p"):.2f} actual rt Q1={D.gap_rt["2026-01-01"]:.2f}')
print('  revisions: 2019 avg current-vintage gap',round(D.gap['2019'].mean(),2),'real-time',round(D.gap_rt['2019'].mean(),2), ' 2015-19 current',round(D.gap['2015':'2019'].mean(),2),'rt',round(D.gap_rt['2015':'2019'].mean(),2))
# 7 trend u*
d7=D[['gap','ur_15p']].loc['2003':'2019'].dropna().copy(); d7['t']=np.arange(len(d7))/4
m7=sm.OLS(d7.gap,sm.add_constant(d7[['ur_15p','t']])).fit()
t26=(pd.Timestamp('2026-01-01')-d7.index[0]).days/365.25
us26=-(m7.params.const+m7.params.t*t26)/m7.params.ur_15p
print('\nTREND u*: beta',round(m7.params.ur_15p,2),'u* trend per yr',round(-m7.params.t/m7.params.ur_15p,3),'u* 2003',round(-m7.params.const/m7.params.ur_15p,2),'u* 2019',round(-(m7.params.const+m7.params.t*16.75)/m7.params.ur_15p,2),'u* 2026 extrap',round(us26,2),'implied Q1', round(m7.params.const+m7.params.ur_15p*uQ1+m7.params.t*t26,2),'R2',round(m7.rsquared,2))
# 8 difference form
y=np.log(D.gdp)*100
g4=y.diff(4); du4=D.ur_15p.diff(4)
dd=pd.concat([g4.rename('g'),du4.rename('du')],axis=1).loc['2003':'2019'].dropna()
m8=sm.OLS(dd.du,sm.add_constant(dd.g)).fit(cov_type='HAC',cov_kwds={'maxlags':4})
print('\nDIFFERENCE FORM du4~g4 2003-19: beta',round(m8.params.g,3),'const',round(m8.params.const,3),'breakeven growth',round(-m8.params.const/m8.params.g,2),'R2',round(m8.rsquared,2))
for qq in ['2024-04-01','2025-01-01','2025-04-01','2025-10-01','2026-01-01','2026-04-01']:
    q=pd.Timestamp(qq); print(f'  {q.date()}: g4={g4[q]:.2f} du4={du4[q]:.2f} predicted du4={m8.params.const+m8.params.g*g4[q]:.2f}')
# per working-age-person version using LF growth
lf=np.log(Q.lf_15p)*100; lfg=lf.diff(4)
dd2=pd.concat([g4.rename('g'),du4.rename('du'),lfg.rename('lfg')],axis=1).loc['2003':'2019'].dropna()
m9=sm.OLS(dd2.du,sm.add_constant(dd2[['g','lfg']])).fit(cov_type='HAC',cov_kwds={'maxlags':4})
print('  with LF growth: beta_g',round(m9.params.g,3),'beta_lf',round(m9.params.lfg,3),'const',round(m9.params.const,3),'R2',round(m9.rsquared,2))
for qq in ['2024-04-01','2025-04-01','2026-04-01']:
    q=pd.Timestamp(qq); print(f'   {q.date()}: lfg={lfg[q]:.2f} breakeven g={-(m9.params.const+m9.params.lfg*lfg[q])/m9.params.g:.2f} actual g={g4[q]:.2f}')
D.to_csv('okun_panel.csv')
