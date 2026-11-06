"""Uncertainty bands: time-varying u* with the drift variance fixed at plausible values (pile-up check),
the real-time regression's full prediction interval, and the dispersion of Bank gap revisions."""
import pandas as pd,numpy as np,statsmodels.api as sm,warnings; warnings.filterwarnings('ignore')
from scipy.stats import norm
D=pd.read_csv('okun_panel.csv',index_col=0,parse_dates=True)
uQ1=D.ur_15p['2026-01-01']
d=D[['gap','ur_15p']].loc['2003':'2019'].dropna()
uc=sm.tsa.UnobservedComponents(d.gap,level='llevel',exog=d[['ur_15p']]).fit(disp=False)
print('free UC params',uc.params.round(4).to_dict())
for s2l in [0.0025,0.01,0.025,0.05,float(uc.params['sigma2.level'])]:
    r=sm.tsa.UnobservedComponents(d.gap,level='llevel',exog=d[['ur_15p']]).fit_constrained({'sigma2.level':s2l},disp=False)
    b=r.params['beta.ur_15p']; c=r.filtered_state[0,-1]; v=r.filtered_state_cov[0,0,-1]
    sd=np.sqrt(v+25*s2l+r.params['sigma2.irregular']); mu=c+b*uQ1
    print(f'sig2_level={s2l:.4f}: beta={b:.2f} sig2_irr={r.params["sigma2.irregular"]:.3f} u*2019={-c/b:.2f} implied={mu:.2f} 68%=[{mu-sd:.2f},{mu+sd:.2f}] u* drift sd/yr={np.sqrt(4*s2l)/abs(b):.2f} P(gap>-1.3)={1-norm.cdf((-1.3-mu)/sd):.2f}')
r=D[['gap_rt','ur_15p']].loc['2011':'2019'].dropna()
h=sm.OLS(r.gap_rt,sm.add_constant(r.ur_15p)).fit(cov_type='HAC',cov_kwds={'maxlags':4})
f=h.get_prediction(np.array([[1,uQ1]])).summary_frame(alpha=0.32)
sd=(f.obs_ci_upper-f['mean']).iloc[0]
print('real-time: mean',round(f['mean'].iloc[0],2),'68% PI',round(f.obs_ci_lower.iloc[0],2),round(f.obs_ci_upper.iloc[0],2),'P(gap>-1.3)',round(1-norm.cdf((-1.3-f['mean'].iloc[0])/sd),2))
rr=(D.gap-D.gap_rt).loc['2011':'2019'].dropna(); print('Bank revisions 2011-19: mean',round(rr.mean(),2),'sd',round(rr.std(),2),'RMS',round(np.sqrt((rr**2).mean()),2))
