"""Law-constrained outer calibration; NOT verified attainable policy inputs.

New Irissie/Codex arithmetic, not team estimation code. Missing certification
support is deliberately relaxed; the model-readiness gate therefore stays shut.
"""
from pathlib import Path
import hashlib
import itertools
import json
import re

import numpy as np
import pandas as pd


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def codes(text):
    return sorted({c.replace('.', '') for c in re.findall(
        r'\b\d{4}(?:\.\d{2}(?:\.\d{2}(?:\d{2})?)?)?\b', text)
        if int(c[:2]) <= 97 and ('.' in c or not 1900 <= int(c) <= 2100)})


def sections(text):
    hits = list(re.finditer(r'(?m)^\s*\(([ivx]+)\)\s+(?:Articles|Derivative)', text))
    return {h.group(1): codes(text[h.end():hits[n+1].start() if n+1 < len(hits)
                                 else text.index('(d) Headings')])
            for n, h in enumerate(hits)}


FEATURES = ['banned', 'steel_al_possible', 'russian_al_possible',
            'auto_possible', 'other_232_possible', 'family338',
            'copper_current', 'copper_wire', 'copper_added']


def state_vectors(features, cases):
    """Enumerate shared reference states and all seven counterfactual vectors.

    General eligibility and taxable/customs support are unknown. Inactive
    states are allowed even where actual evidence might force active status.
    That relaxation is explicit, not a statement of actual legal eligibility.
    """
    (banned, metal, russian, auto, other, family, cu, wire, added) = features
    if banned:
        return np.zeros((1, len(cases))), ['unchanged_ban_no_tariff_equivalent']
    states, labels = [], []
    sector_options = ['none']
    if metal:
        sector_options.append('steel_al')
    if auto:
        sector_options.append('auto')
    if cu:
        sector_options.append('copper_50')
    if wire:
        sector_options.extend(['wire_10', 'wire_25', 'wire_use_zero'])
    # Russian-origin material is not inferred absent from country=Canada.
    # Its separate headings are not in the listed .82 non-stacking exception.
    if russian:
        sector_options.append('russian_al')
        if auto:
            sector_options.append('russian_al_auto')
    for sector, o, civil, general_already, ordinary in itertools.product(
            sector_options, range(1+int(other)), (0, 1), (0, 1), (0, 1)):
        is_auto = sector in ['auto', 'russian_al_auto']
        is_metal = sector in ['steel_al', 'copper_50', 'wire_10', 'wire_25', 'wire_use_zero']
        is_russian = sector in ['russian_al', 'russian_al_auto']
        # Families 1/3 may stack; the specified sector exception is family 2.
        f_ref = bool(family and not civil and not (family == 2 and (is_auto or is_metal or o)))
        base_metal = 50 if sector in ['steel_al', 'copper_50'] else 10 if sector == 'wire_10' else 25 if sector == 'wire_25' else 0
        easing_sector = (200 if is_russian else 50 if sector == 'steel_al' else 0) + (25 if is_auto else 0)
        vector = []
        for case in cases:
            if case['direction'] == 'de_escalation':
                delta = -.5*easing_sector - (50-case['338_rate_pct'])*f_ref
            else:
                new_cu = bool((cu or wire or (added and case['copper_scope'] == 'expanded_primary')) and not is_auto)
                # Retain any higher, unchanged non-copper component; never
                # add another 50pp on already-50% copper.
                copper_delta = max(0, 50-base_metal) if new_cu and not is_russian else 0
                f_new = bool(family and not civil and not (family == 2 and (is_auto or is_metal or o or new_cu)))
                named = sector in ['steel_al', 'auto', 'russian_al', 'russian_al_auto']
                all_special = named or is_metal or bool(o) or bool(family) or new_cu
                excluded = all_special if case['overlap'] == 'extended_nonstacking' else named
                general_delta = 10*int(not general_already and not excluded)
                delta = copper_delta + 50*(int(f_new)-int(f_ref)) + general_delta
            vector.append(float(delta)*ordinary)
        states.append(vector)
        labels.append(f'{sector}|other232={o}|338relief={civil}|general_already10={general_already}|ordinary={ordinary}')
    return np.asarray(states), labels


def calculate(repo, support):
    repo, support = Path(repo), Path(support)
    data = repo/'data/raw/etr_policy_components_2026-10-13'
    common = repo/'data/raw/etr_tariff_risk_2026-10-13'
    adaptation = repo/'data/raw/etr_adaptation_2026-10-13'
    for folder in [data, common, adaptation]:
        for name, expected in json.loads((folder/'sha256.json').read_text(encoding='utf-8')).items():
            assert digest(folder/name) == expected, (folder.name, name)
    scopes = json.loads((data/'legal_scope_codes.json').read_text(encoding='utf-8'))
    cross = json.loads((adaptation/'copper_crosswalk.json').read_text(encoding='utf-8'))
    cases = json.loads((adaptation/'approved_design.json').read_text(encoding='utf-8'))['cases']
    keys = ['hs10', 'country_subcode', 'rate_provision']
    frames = [pd.read_csv(data/f'census_canada_hs10_2026_{m}.csv', dtype={k:str for k in keys}).set_index(keys)
              for m in ['03', '06']]
    basket = frames[1][['imports_ytd', 'duties_ytd']].subtract(frames[0][['imports_ytd', 'duties_ytd']], fill_value=0).reset_index()
    basket = basket.rename(columns={'imports_ytd':'imports_Q2', 'duties_ytd':'duties_Q2'})
    assert (basket[['imports_Q2', 'duties_Q2']] >= 0).all().all()
    def mask(prefixes):
        return basket.hs10.str.startswith(tuple(prefixes)) if prefixes else pd.Series(False, index=basket.index)
    n16 = (support/'note_16.txt').read_text(encoding='utf-8')
    n19 = (support/'note_19.txt').read_text(encoding='utf-8')
    groups = sections(n16)
    assert set(groups) == {'i','ii','iii','iv','v','vi','vii','viii','ix','x','xi'}
    assert groups['v'] == cross['current_note16_c_v_prefixes']
    assert groups['viii'] == cross['current_note16_c_viii_prefixes']
    n33 = (support/'note_33.txt').read_text(encoding='utf-8')
    g_start = re.search(r'(?m)^\s*\(g\)', n33).start()
    g_stop = re.search(r'(?m)^\s*\(h\)', n33).start()
    parts = codes(n33[g_start:g_stop])
    n38 = (support/'note_38.txt').read_text(encoding='utf-8')
    i_start = re.search(r'(?m)^\s*\(i\)', n38).start()
    i_stop = re.search(r'(?m)^\s*\(j\)', n38).start()
    excluded38 = codes(n38[i_start:i_stop])
    basket['banned'] = mask(scopes['import_exclusion_codes'])
    basket['steel_al_possible'] = mask(sorted({c for k in ['i','ii','iii','iv','vi','vii','ix','x','xi'] for c in groups[k]}))
    # Note 19 includes historical lists too: this is a deliberate SUPERSET.
    basket['russian_al_possible'] = mask(sorted(set(codes(n19)) | {c for k in ['i','ii','vi','ix'] for c in groups[k]}))
    certified_superset = ~basket.hs10.str[:2].isin(['72','73','76']) & ~mask(parts) & ~mask(excluded38)
    basket['auto_possible'] = mask(cross['listed_vehicle_prefixes']) | mask(parts) | certified_superset
    basket['uncertified_parts_superset'] = certified_superset
    # This over-includes non-listed sectors and dated conditional classifications;
    # it only adds uncertainty states, and therefore cannot tighten an enclosure.
    basket['other_232_possible'] = mask(sorted({c for v in scopes['potential_232_scope_by_US_note'].values() for c in v}))
    basket['family338'] = 0
    for family, values in scopes['US_note_51_338'].items():
        assert (basket.loc[mask(values), 'family338'] == 0).all()
        basket.loc[mask(values), 'family338'] = int(family)
    basket['copper_current'] = mask(groups['v'])
    basket['copper_wire'] = mask(groups['viii'])
    basket['copper_added'] = mask(cross['expanded_candidate_prefixes']) & ~basket.copper_current & ~basket.copper_wire
    basket['sector'] = basket.hs10.str[:2].map({'27':'Energy','72':'Iron and steel','73':'Iron and steel','76':'Aluminium','87':'Vehicles','44':'Wood'}).fillna('Other chapters')
    weights = pd.read_csv(common/'fixed_export_weights_2024.csv')
    weights = weights[weights.weight_scheme.eq('6group_2024')].set_index('sector').weight_fraction
    basket['aggregate_weight'] = basket.imports_Q2/basket.imports_Q2.sum()
    basket['fixed_weight'] = basket.sector.map(weights)*basket.imports_Q2/basket.groupby('sector').imports_Q2.transform('sum')
    anchor = pd.read_csv(common/'original_observed_etr.csv').iloc[-1]
    weighted = pd.read_csv(common/'model_input_weighted_etr.csv').WEIGHTED_ETR.iloc[-1]
    assert basket.imports_Q2.sum() == anchor.imports and basket.duties_Q2.sum() == anchor.duties
    assert abs(basket.fixed_weight.sum()-1) < 1e-12
    sec = basket.groupby('sector')[['imports_Q2','duties_Q2']].sum()
    assert abs((100*sec.duties_Q2/sec.imports_Q2*weights).sum()-weighted) < 1e-12
    grouped = basket.groupby(FEATURES, dropna=False)[['aggregate_weight','fixed_weight','imports_Q2']].sum().reset_index()
    tables, witnesses, joint = [], [], []
    matrices, labels = [], []
    for row in grouped.itertuples(index=False):
        v, l = state_vectors(tuple(getattr(row, k) for k in FEATURES), cases)
        assert np.isfinite(v).all()
        matrices.append(v); labels.append(l)
    for measure, column, historical in [('aggregate','aggregate_weight',anchor.etr), ('fixed_2024_six_group','fixed_weight',weighted)]:
        w = grouped[column].to_numpy()
        for j, case in enumerate(cases):
            lo = sum(float(v[:,j].min())*weight for v, weight in zip(matrices, w))
            hi = sum(float(v[:,j].max())*weight for v, weight in zip(matrices, w))
            tables.append(dict(case=case['case'], measurement=measure, delta_outer_lower_pp=lo,
                               delta_outer_upper_pp=hi, historical_Q2_ETR_pct=historical,
                               bound_type='JOINT_RULE_CONSTRAINED_OUTER_ENCLOSURE',
                               endpoint_attainability_verified=False, model_input_ready=False))
            for side, fun in [('lower',np.argmin),('upper',np.argmax)]:
                all_cases = np.zeros(len(cases))
                for k, (v, weight) in enumerate(zip(matrices, w)):
                    idx = int(fun(v[:,j])); all_cases += weight*v[idx]
                    witnesses.append(dict(measurement=measure, target_case=case['case'], side=side,
                                          group=k, state=labels[k][idx], target_delta_pp=v[idx,j], weight=weight))
                for c, value in zip(cases, all_cases):
                    joint.append(dict(measurement=measure, target_case=case['case'], side=side,
                                      evaluated_case=c['case'], delta_pp=value))
                expected = lo if side == 'lower' else hi
                assert abs(all_cases[j]-expected) < 1e-10
    coverage = []
    for feature in FEATURES + ['uncertified_parts_superset']:
        selected = basket[feature].astype(bool)
        coverage.append(dict(feature=feature, positive_import_cells=int((selected & basket.imports_Q2.gt(0)).sum()),
                             imports_USD=int(basket.loc[selected,'imports_Q2'].sum()),
                             aggregate_share_pct=100*basket.loc[selected,'aggregate_weight'].sum(),
                             fixed_share_pct=100*basket.loc[selected,'fixed_weight'].sum()))
    return dict(bounds=pd.DataFrame(tables), coverage=pd.DataFrame(coverage),
                groups=grouped, witnesses=pd.DataFrame(witnesses), joint_vectors=pd.DataFrame(joint),
                reconciliation=dict(imports_USD=int(anchor.imports), duties_USD=int(anchor.duties),
                                    aggregate_Q2_pct=float(anchor.etr), fixed_Q2_pct=float(weighted)))


def calculate_boc_bridge(repo, support):
    """Presentation bridge authorized by the human, not exact tariff microsimulation.

    Fixed 2024 six-group shares follow BoC's weighting principle. The observable
    sector burden, HS2 normal-duty allowance and standard-rule coverage are our
    additional, explicit approximations. No hidden midpoint or missing field
    imputation is used. Source/collection uncertainty is NOT a posterior band.
    """
    repo, support = Path(repo), Path(support)
    data = repo/'data/raw/etr_policy_components_2026-10-13'
    common = repo/'data/raw/etr_tariff_risk_2026-10-13'
    design_dir = repo/'data/raw/etr_adaptation_2026-10-13'
    for folder in [data, common, design_dir, support]:
        for name, expected in json.loads((folder/'sha256.json').read_text(encoding='utf-8')).items():
            assert digest(folder/name) == expected, (folder.name, name)
    scopes = json.loads((data/'legal_scope_codes.json').read_text(encoding='utf-8'))
    cross = json.loads((design_dir/'copper_crosswalk.json').read_text(encoding='utf-8'))
    cases = json.loads((design_dir/'approved_design.json').read_text(encoding='utf-8'))['cases']
    keys = ['hs10','country_subcode','rate_provision']
    a,b = [pd.read_csv(data/f'census_canada_hs10_2026_{m}.csv', dtype={k:str for k in keys}).set_index(keys)
           for m in ['03','06']]
    v = b[['imports_ytd','duties_ytd']].subtract(a[['imports_ytd','duties_ytd']],fill_value=0).reset_index()
    v = v.rename(columns={'imports_ytd':'imports_Q2','duties_ytd':'duties_Q2'})
    assert (v[['imports_Q2','duties_Q2']]>=0).all().all()
    def mask(prefixes):
        return v.hs10.str.startswith(tuple(prefixes))
    n16 = sections((support/'note_16.txt').read_text(encoding='utf-8'))
    text = (support/'note_33.txt').read_text(encoding='utf-8')
    parts = codes(text[re.search(r'(?m)^\s*\(g\)',text).start():re.search(r'(?m)^\s*\(h\)',text).start()])
    v['hs2'] = v.hs10.str[:2]
    v['sector'] = v.hs2.map({'27':'Energy','72':'Iron and steel','73':'Iron and steel','76':'Aluminium','87':'Vehicles','44':'Wood'}).fillna('Other chapters')
    w = pd.read_csv(common/'fixed_export_weights_2024.csv',dtype={'sector':str})
    normal = w[w.weight_scheme.eq('hs2_2024')].set_index('sector')
    normal = 100*normal.baseline_duties_usd/normal.baseline_imports_usd
    group_w = w[w.weight_scheme.eq('6group_2024')].set_index('sector').weight_fraction
    v['normal_2024_hs2_pct'] = v.hs2.map(normal)
    assert v.normal_2024_hs2_pct.notna().all()
    v['aggregate_weight'] = v.imports_Q2/v.imports_Q2.sum()
    v['fixed_weight'] = v.sector.map(group_w)*v.imports_Q2/v.groupby('sector').imports_Q2.transform('sum')
    observed = pd.read_csv(common/'original_observed_etr.csv').iloc[-1]
    weighted = pd.read_csv(common/'model_input_weighted_etr.csv').WEIGHTED_ETR.iloc[-1]
    assert v.imports_Q2.sum()==observed.imports and v.duties_Q2.sum()==observed.duties
    sec = v.groupby('sector')[['imports_Q2','duties_Q2']].sum()
    assert abs((100*sec.duties_Q2/sec.imports_Q2*group_w).sum()-weighted)<1e-12
    assert abs(v.fixed_weight.sum()-1)<1e-12
    banned = mask(scopes['import_exclusion_codes'])
    # Observable normal-entry screen, explicitly approximate where RP10
    # combines chapter-97 and chapter-98 treatment.
    ordinary = v.hs2.astype(int).between(1,97) & v.rate_provision.isin(['10','18','19','61','62','64','69','70','79'])
    civil = v.country_subcode.eq('C') & mask(scopes['conditional_civil_aircraft_exclusion'])
    normal_entry = ordinary & ~banned & ~civil
    cusma = v.country_subcode.isin(['S','S+'])
    metal = mask(sorted({c for k in ['i','ii','iii','iv','vi','vii','ix','x','xi'] for c in n16[k]}))
    vehicle = mask(cross['listed_vehicle_prefixes'])
    listed_parts = mask(parts)
    current_cu = mask(cross['current_note16_c_v_prefixes'])
    wire = mask(cross['current_note16_c_viii_prefixes'])
    added_cu = mask(cross['expanded_candidate_prefixes']) & ~current_cu & ~wire
    other232 = mask(sorted({c for x in scopes['potential_232_scope_by_US_note'].values() for c in x}))
    family = np.zeros(len(v), dtype=int)
    for k,prefixes in scopes['US_note_51_338'].items():
        select = mask(prefixes).to_numpy(); assert (family[select]==0).all(); family[select] = int(k)
    named = metal | vehicle | listed_parts
    # Freeze an OBSERVABLE portfolio partition rather than inventing end-use
    # certification or a non-US vehicle-content share.
    v['portfolio'] = 'unchanged'
    v.loc[normal_entry & metal & ~current_cu & ~wire, 'portfolio'] = 'steel_aluminum'
    v.loc[normal_entry & listed_parts & ~cusma, 'portfolio'] = 'listed_nonCUSMA_auto_parts'
    v.loc[normal_entry & vehicle, 'portfolio'] = 'passenger_vehicles'
    v['sector_component_proxy_pp'] = 0.
    portfolio_rows = []
    for name,cap in [('steel_aluminum',50.),('listed_nonCUSMA_auto_parts',25.),('passenger_vehicles',25.)]:
        ix = v.portfolio.eq(name); value = float(v.loc[ix,'imports_Q2'].sum())
        duty = float(v.loc[ix,'duties_Q2'].sum())
        baseline = float((v.loc[ix,'imports_Q2']*v.loc[ix,'normal_2024_hs2_pct']).sum()/value) if value else 0.
        rate = 100*duty/value if value else 0.
        proxy = float(np.clip(rate-baseline,0,cap))
        v.loc[ix,'sector_component_proxy_pp'] = proxy
        portfolio_rows.append(dict(portfolio=name,imports_USD=value,duties_USD=duty,
            observed_Q2_rate_pct=rate,normal_duty_proxy_pct=baseline,ordinary_sector_cap_pct=cap,
            effective_sector_proxy_pct=proxy,source='Frozen Census totals; additional empirical component assumption'))
    ref338 = normal_entry & (family>0) & ~((family==2) & (other232 | named | current_cu | wire))
    # Do not classify a positive-duty S/S+ cell as generally non-exempt.
    ref_general = normal_entry & ~cusma & ~other232 & ~named & ~current_cu & ~wire
    v['reference_338_component_pp'] = 50*ref338.astype(float)
    v['reference_general_component_pp'] = 10*ref_general.astype(float)
    components, inputs = [], []
    for case in cases:
        if case['direction']=='de_escalation':
            general_delta = np.zeros(len(v)); copper_delta = np.zeros(len(v))
            sector_delta = -.5*v.sector_component_proxy_pp.to_numpy()
            levy_delta = -(50-case['338_rate_pct'])*ref338.astype(float).to_numpy()
        else:
            future_cu = normal_entry & (current_cu | wire | (added_cu if case['copper_scope']=='expanded_primary' else False)) & ~vehicle & ~listed_parts
            copper_delta = (50*(future_cu & added_cu).astype(float)+25*(future_cu & wire).astype(float)).to_numpy()
            # Current 50% copper is retained, never charged another 50pp.
            assert not np.any(copper_delta[current_cu.to_numpy()])
            levy_delta = -50*(ref338 & (family==2) & future_cu).astype(float).to_numpy()
            blocked = (named | other232 | (family>0) | future_cu) if case['overlap']=='extended_nonstacking' else named
            general_delta = 10*(normal_entry & ~blocked & ~ref_general).astype(float).to_numpy()
            sector_delta = np.zeros(len(v))
        total = general_delta+copper_delta+sector_delta+levy_delta
        for measurement,column,anchor in [('aggregate','aggregate_weight',float(observed.etr)),('weighted','fixed_weight',float(weighted))]:
            weights = v[column].to_numpy()
            reference = anchor+float(weights @ (v.reference_338_component_pp+v.reference_general_component_pp).to_numpy())
            delta = float(weights @ total)
            primary = case['case'] in ['E_expanded_primary_extended_nonstacking','D_primary']
            inputs.append(dict(case=case['case'],measurement=measurement,primary=primary,
                historical_Q2_ETR_pct=anchor,computational_reference_pct=reference,
                delta_ETR_pp=delta,computational_scenario_pct=reference+delta,
                effective_quarter='2026Q4',calibration_type='BOC_INSPIRED_OBSERVABLE_COMPONENT_BRIDGE',
                exact_legal_microsimulation=False,reference_is_observed_ETR=False))
            for label,arr in [('general10',general_delta),('copper',copper_delta),('sector_easing_proxy',sector_delta),('338_change',levy_delta)]:
                components.append(dict(case=case['case'],measurement=measurement,component=label,delta_ETR_pp=float(weights @ arr)))
    inputs = pd.DataFrame(inputs); components = pd.DataFrame(components)
    for row in inputs.itertuples():
        subset = components[(components.case==row.case)&(components.measurement==row.measurement)]
        assert abs(subset.delta_ETR_pp.sum()-row.delta_ETR_pp)<1e-12
        assert row.computational_scenario_pct>=0
    return dict(inputs=inputs,components=components,portfolios=pd.DataFrame(portfolio_rows),basket=v,
                reconciliation=dict(imports_USD=int(observed.imports),duties_USD=int(observed.duties),
                                    aggregate_Q2_pct=float(observed.etr),fixed_Q2_pct=float(weighted)))
