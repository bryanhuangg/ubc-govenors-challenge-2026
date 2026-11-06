"""October 31, 2026 refresh after the October MPR: evaluates the slack checks at the latest quarter.

Same regressions as okun3.py and okun4.py (fitted 2003-2019 or 2011-2019, so the fits do not change); what changes is
where they are evaluated: Q3 2026 unemployment (LFS, 6.43%), the Q3 2026 BOS (released October 19), and the Bank's
current-vintage gaps from Valet (gaps_2026oct.json, pulled October 31: Q2 2026 now -0.9).
Inputs: okun_panel.csv, bos_2026q3.json (Valet group BOS), gaps_2026oct.json. Output printed; saved as results_part5.txt.
"""
import json, pandas as pd, numpy as np, statsmodels.api as sm, warnings; warnings.filterwarnings('ignore')
from scipy.stats import norm
D = pd.read_csv('okun_panel.csv', index_col=0, parse_dates=True)
def valet(f):
    b = json.load(open(f))
    rows = {o['d']: {k: float(v['v']) for k, v in o.items() if k != 'd' and v.get('v') not in (None, '')} for o in b['observations']}
    B = pd.DataFrame(rows).T.sort_index(); B.index = pd.to_datetime(B.index); return B
G = valet('gaps_2026oct.json')
print('Bank current-vintage MPR gap, last 6 quarters:', G.INDINF_OUTGAPMPR_Q.dropna().tail(6).to_dict())
old = D.gap.copy()
D['gap'] = G.INDINF_OUTGAPMPR_Q.reindex(D.index).combine_first(D.gap)
print('revisions vs Oct 11 panel (2024-):', (D.gap - old).loc['2024':].dropna().round(2).to_dict())
B = valet('bos_2026q3.json')
D['cap'] = (B.CAPACITYSOME + B.CAPACITYSIGNIF).reindex(D.index); D['lsh'] = B.LABSHORTYES.reindex(D.index)
Q = ['2026-01-01', '2026-04-01', '2026-07-01']
print('Unemployment (15+, quarterly avg):', D.ur_15p.loc[Q].round(2).to_dict())

print('\nBOS-IMPLIED GAP (fit 2003-2019 on the current-vintage gap)')
for x in ['cap', 'lsh']:
    d = D[['gap', x]].loc['2003':'2019'].dropna(); m = sm.OLS(d.gap, sm.add_constant(d[x])).fit()
    for q in Q:
        print(f'  {x} {q[:7]} value {D[x][q]:.0f} implied gap {m.params.const + m.params[x] * D[x][q]:.2f} R2 {m.rsquared:.2f}')

print('\nOKUN, REAL-TIME GAPS (2011-2019, HAC), 68% PI')
r = D[['gap_rt', 'ur_15p']].loc['2011':'2019'].dropna()
h = sm.OLS(r.gap_rt, sm.add_constant(r.ur_15p)).fit(cov_type='HAC', cov_kwds={'maxlags': 4})
for q in Q:
    f = h.get_prediction(np.array([[1, D.ur_15p[q]]])).summary_frame(alpha=0.32)
    print(f'  {q[:7]}: mean {f["mean"].iloc[0]:.2f}  68% PI {f.obs_ci_lower.iloc[0]:.2f} {f.obs_ci_upper.iloc[0]:.2f}')

print('\nOKUN, DRIFTING u* (UC, sigma2.level 0.01 = 0.13 pt/yr), 68%')
d = D[['gap', 'ur_15p']].loc['2003':'2019'].dropna()
s2l = 0.01
rr = sm.tsa.UnobservedComponents(d.gap, level='llevel', exog=d[['ur_15p']]).fit_constrained({'sigma2.level': s2l}, disp=False)
b = rr.params['beta.ur_15p']; c = rr.filtered_state[0, -1]; v = rr.filtered_state_cov[0, 0, -1]
for q, hq in zip(Q, [25, 26, 27]):
    sd = np.sqrt(v + hq * s2l + rr.params['sigma2.irregular']); mu = c + b * D.ur_15p[q]
    print(f'  {q[:7]}: implied {mu:.2f}  68% [{mu - sd:.2f}, {mu + sd:.2f}]')
