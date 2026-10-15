"""Absolute CPI baseline and finite US-export level scenarios from saved draws."""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1]/'data'
TITLE = 'US Export Shock Scenarios'
SUBTITLE = 'Canadian exports to the US fall 5% or 10% for eight quarters from 2026Q4, then recover in 2028Q4'
SOURCE = 'Source: Statistics Canada 12-10-0127-01 (v1001838700), BoC headline CPI, team p8 SBVAR-X.'
NOTES = 'Medians only. 90% intervals in notebook. All draws retained (50.9% unstable). History ends 2026Q2.'
DISPLAY_END = '2028Q2'


@chart('export_level_cpi')
def export_level_cpi(mode='slide', figsize=None):
    return _export_level_outlook('cpi', mode, figsize)


@chart('export_level_gdp')
def export_level_gdp(mode='slide', figsize=None):
    return _export_level_outlook('gdp', mode, figsize)


def _export_level_outlook(outcome, mode, figsize):
    is_cpi = outcome == 'cpi'
    history_column = 'cpi_yoy_percent' if is_cpi else 'gdp_growth_saar_percent'
    meta = json.loads((DATA/f'export_level_{outcome}_2026-10-14.json').read_text(encoding='utf-8'))
    for name,digest in meta['files_sha256_lf'].items():
        if hashlib.sha256((DATA/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest() != digest:
            raise ValueError(f'Frozen export-slide data differs: {name}')
    forecasts = pd.read_csv(DATA/f'export_level_{outcome}_2026-10-14.csv')
    history = pd.read_csv(DATA/f'export_level_{outcome}_history_2026-10-14.csv')
    history = history[history.quarter.ge('2023Q3')]
    cases = [('baseline','Baseline',bg.P['series'][3]),
             ('level_minus5_8q','-5%',bg.P['accent']),
             ('level_minus10_8q','-10%',bg.P['primary'])]
    assert meta['slide_duration_quarters'] == 8 and meta['export_destination'] == 'United States'
    assert len(forecasts)==(70 if is_cpi else 30) and len(history)==12
    forecasts = forecasts[forecasts.quarter.le(DISPLAY_END)]
    labels = [case[1] for case in cases]
    title = TITLE if is_cpi else 'US Export Shock Scenarios: GDP Growth'
    source = SOURCE if is_cpi else 'Source: Statistics Canada 12-10-0127-01 and 36-10-0104-01, team p8 SBVAR-X.'
    notes = NOTES if is_cpi else 'Medians only. All original draws retained (50.9% unstable). Full export-level recovery in 2028Q4 is imposed.'
    cv = bg.make_canvas(title=title,subtitle=SUBTITLE,source=source,notes=notes,
                        mode=mode,figsize=figsize,legend_labels=labels,xlabel=True)
    ax = cv.axes[0]
    n = len(history)
    horizon = forecasts[forecasts.scenario.eq('baseline')].shape[0]
    x = np.arange(n,n+horizon)
    shown = forecasts[forecasts.scenario.isin([c[0] for c in cases])]
    lo = np.floor(min(shown['median'].min(),history[history_column].min()))
    hi = np.ceil(max(shown['median'].max(),history[history_column].max()))
    ax.axvspan(n-.5,n+horizon-.7,color=bg.P['band'],zorder=.5,lw=0)
    ax.text((n-.5+n+horizon-.7)/2,.98,'Forecast',transform=ax.get_xaxis_transform(),
            ha='center',va='top',style='italic',color=bg.N('muted'),
            fontsize=bg.F('annotation',cv.scale))
    handles = []
    for key,label,color in cases:
        d = forecasts[forecasts.scenario.eq(key)]
        assert len(d)==horizon and np.isfinite(d[['q05','median','q95']]).all().all()
        line, = ax.plot(np.r_[n-1,x],np.r_[history[history_column].iloc[-1],d['median']],
                        color=color,lw=bg.line_width(mode),label=label,zorder=3)
        handles.append(line)
    ax.plot(np.arange(n),history[history_column],color=bg.P['ink'],lw=bg.line_width(mode),zorder=4)
    ax.axhline(2 if is_cpi else 0,color=bg.N('zero_line'),ls='--',lw=1)
    ax.axvline(n+1,color=bg.N('muted'),ls=':',lw=1)
    ax.text(n+1,.96,'2026Q4',transform=ax.get_xaxis_transform(),ha='center',va='top',
            color=bg.N('muted'),fontsize=bg.F('annotation',cv.scale))
    calendar = history.quarter.tolist()+forecasts[forecasts.scenario.eq('baseline')].quarter.tolist()
    ticks = [i for i,q in enumerate(calendar) if q.endswith('Q1')]
    ax.set_xticks(ticks,[calendar[i][:4] for i in ticks])
    ax.set_ylabel('CPI inflation, year over year' if is_cpi else 'Real GDP growth, q/q annualized')
    ax.yaxis.set_major_formatter(bg.fmt('{x:.0f}%'))
    ax.set_yticks(np.arange(lo,hi+1,1 if is_cpi else 2))
    ax.set_xlim(-.4,n+horizon-.7)
    bg.style_axes(ax,grid='both',ylim=(lo,hi+.15))
    result = bg.finish(cv,handles,labels)
    rows = []
    for key,label,color in cases:
        value = float(forecasts.loc[forecasts.scenario.eq(key)&forecasts.quarter.eq('2026Q4'),'median'].iloc[0])
        explanation = 'Export level unchanged.' if key == 'baseline' else f'Export level {label[1:]} lower.'
        rows.append({'title':label,'text':explanation+'\n'+('CPI' if is_cpi else 'GDP growth')+f': {value:.2f}%'})
    result._boc_meta['sidebar'] = {'heading':'Initial impact: 2026Q4','cases':rows,
        'note':'Nominal US exports. Shown through 2028Q2; full recovery in 2028Q4.'}
    # The requested chart face is Verdana Bold. Keep this local to export
    # figures so other team slides retain their shared font settings.
    from matplotlib.text import Text
    for item in result.findobj(match=Text):
        item.set_fontfamily(['Verdana', 'DejaVu Sans'])
        item.set_fontweight('bold')
    return result
