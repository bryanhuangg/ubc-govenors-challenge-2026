"""Irissie's additional tariff-component arithmetic; not model estimation.

HTS lists are reviewed, frozen extracts, not a legal classification service.
Conditional material/use/patent exclusions produce screening endpoints.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

def calculate(data, common):
    data,common=Path(data),Path(common)
    scopes=json.loads((data/'legal_scope_codes.json').read_text(encoding='utf-8'))
    keys=['hs10','country_subcode','rate_provision']
    a=pd.read_csv(data/'census_canada_hs10_2026_03.csv',dtype={k:str for k in keys}).set_index(keys)
    b=pd.read_csv(data/'census_canada_hs10_2026_06.csv',dtype={k:str for k in keys}).set_index(keys)
    v=b[['imports_ytd','duties_ytd']].subtract(a[['imports_ytd','duties_ytd']],fill_value=0).reset_index()
    v=v.rename(columns={'imports_ytd':'imports_Q2','duties_ytd':'duties_Q2'})
    assert (v[['imports_Q2','duties_Q2']]>=0).all().all()
    v['hs2']=v.hs10.str[:2]
    v['sector']=v.hs2.map({'27':'Energy','72':'Iron and steel','73':'Iron and steel','76':'Aluminium','87':'Vehicles','44':'Wood'}).fillna('Other chapters')
    def matches(codes):return v.hs10.str.startswith(tuple(codes))
    for family,codes in scopes['US_note_51_338'].items():v['scope338_'+family]=matches(codes)
    assert (v[['scope338_1','scope338_2','scope338_3']].sum(axis=1)<=1).all()
    v['scope338_any']=v[['scope338_1','scope338_2','scope338_3']].any(axis=1)
    v['scope232_potential']=matches(sorted({c for codes in scopes['potential_232_scope_by_US_note'].values() for c in codes}))
    v['scope232_unconditional_metals']=v.scope232_potential & v.hs2.isin(['72','73','74','76'])
    v['civil_potential']=matches(scopes['conditional_civil_aircraft_exclusion'])
    v['civil_claim']=v.country_subcode.eq('C')
    v['import_exclusion']=matches(scopes['import_exclusion_codes'])
    v['CUSMA_claim']=v.country_subcode.isin(['S','S+'])
    v['CUSMA_free_entry']=v.CUSMA_claim & v.rate_provision.isin(['10','18','19']) & v.duties_Q2.eq(0)
    v['covered338_lower']=v.scope338_any & ~v.import_exclusion & ~v.civil_potential & ~(v.scope338_2 & v.scope232_potential)
    v['covered338_upper']=v.scope338_any & ~v.import_exclusion & ~v.civil_claim & ~(v.scope338_2 & v.scope232_unconditional_metals)
    v['new10_lower']=v.CUSMA_free_entry & ~v.import_exclusion & ~v.scope338_any & ~v.scope232_potential & ~v.civil_potential & ~v.civil_claim
    v['new10_upper']=v.CUSMA_free_entry & ~v.import_exclusion & ~v.scope338_any & ~v.civil_claim & ~v.scope232_unconditional_metals
    assert (~v.covered338_lower | v.covered338_upper).all()
    assert (~v.new10_lower | v.new10_upper).all()
    w=pd.read_csv(common/'fixed_export_weights_2024.csv')
    w=w[w.weight_scheme.eq('6group_2024')].set_index('sector').weight_fraction
    v['aggregate_weight']=v.imports_Q2/v.imports_Q2.sum()
    v['fixed_group_weight']=v.sector.map(w)*v.imports_Q2/v.groupby('sector').imports_Q2.transform('sum')
    assert np.isclose(v.fixed_group_weight.sum(),1,rtol=0,atol=1e-12)
    observed=pd.read_csv(common/'original_observed_etr.csv').iloc[-1]
    weighted=pd.read_csv(common/'model_input_weighted_etr.csv').WEIGHTED_ETR.iloc[-1]
    assert v.imports_Q2.sum()==observed.imports and v.duties_Q2.sum()==observed.duties
    sec=v.groupby('sector')[['imports_Q2','duties_Q2']].sum()
    assert abs((100*sec.duties_Q2/sec.imports_Q2*w).sum()-weighted)<1e-12
    rows=[]
    for measure,column,anchor in [('aggregate','aggregate_weight',float(observed.etr)),('weighted','fixed_group_weight',float(weighted))]:
        for endpoint in ['lower','upper']:
            covered=float(v.loc[v['covered338_'+endpoint],column].sum())
            eligible=float(v.loc[v['new10_'+endpoint],column].sum())
            reference=anchor+50*covered
            for scenario,delta in [('reference',0.),('escalation',10*eligible),('de_escalation',-50*covered)]:
                rows.append(dict(measurement=measure,coverage_bound=endpoint,scenario=scenario,historical_2026Q2_ETR_pct=anchor,
                    covered_338_basket_share=covered,eligible_new10_basket_share=eligible,tariff_only_reference_input_pct=reference,
                    delta_relative_reference_pp=delta,scenario_input_pct=reference+delta,current_observed_ETR_claimed=False,
                    calibration_status='CONDITIONAL_SCOPE_BOUNDS_NOT_EXACT_REALIZED_ETR'))
    return pd.DataFrame(rows),v
