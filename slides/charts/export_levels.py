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


@chart('export_level_cpi')
def export_level_cpi(mode='slide', figsize=None):
    meta = json.loads((DATA/'export_level_cpi_2026-10-14.json').read_text(encoding='utf-8'))
    for name,digest in meta['files_sha256_lf'].items():
        if hashlib.sha256((DATA/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest() != digest:
            raise ValueError(f'Frozen export-slide data differs: {name}')
    forecasts = pd.read_csv(DATA/'export_level_cpi_2026-10-14.csv')
    history = pd.read_csv(DATA/'export_level_cpi_history_2026-10-14.csv')
    history = history[history.quarter.ge('2023Q3')]
    cases = [('baseline','Baseline',bg.P['series'][3]),
             ('level_minus5_8q','-5%',bg.P['accent']),
             ('level_minus10_8q','-10%',bg.P['primary'])]
    assert meta['slide_duration_quarters'] == 8 and meta['export_destination'] == 'United States'
    assert len(forecasts)==70 and len(history)==12
    labels = [case[1] for case in cases]
    cv = bg.make_canvas(title=TITLE,subtitle=SUBTITLE,source=SOURCE,notes=NOTES,
                        mode=mode,figsize=figsize,legend_labels=labels,xlabel=True)
    ax = cv.axes[0]
    n = len(history)
    x = np.arange(n,n+10)
    shown = forecasts[forecasts.scenario.isin([c[0] for c in cases])]
    lo = np.floor(min(shown['median'].min(),history.cpi_yoy_percent.min()))
    hi = np.ceil(max(shown['median'].max(),history.cpi_yoy_percent.max()))
    ax.axvspan(n-.5,n+9.3,color=bg.P['band'],zorder=.5,lw=0)
    ax.text((n-.5+n+9.3)/2,.98,'Forecast',transform=ax.get_xaxis_transform(),
            ha='center',va='top',style='italic',color=bg.N('muted'),
            fontsize=bg.F('annotation',cv.scale))
    handles = []
    for key,label,color in cases:
        d = forecasts[forecasts.scenario.eq(key)]
        assert len(d)==10 and np.isfinite(d[['q05','median','q95']]).all().all()
        line, = ax.plot(np.r_[n-1,x],np.r_[history.cpi_yoy_percent.iloc[-1],d['median']],
                        color=color,lw=bg.line_width(mode),label=label,zorder=3)
        handles.append(line)
    ax.plot(np.arange(n),history.cpi_yoy_percent,color=bg.P['ink'],lw=bg.line_width(mode),zorder=4)
    ax.axhline(2,color=bg.N('zero_line'),ls='--',lw=1)
    calendar = history.quarter.tolist()+forecasts[forecasts.scenario.eq('baseline')].quarter.tolist()
    ticks = [i for i,q in enumerate(calendar) if q.endswith('Q1')]
    ax.set_xticks(ticks,[calendar[i][:4] for i in ticks])
    ax.set_ylabel('CPI inflation, year over year')
    ax.yaxis.set_major_formatter(bg.fmt('{x:.0f}%'))
    ax.set_yticks(np.arange(lo,hi+1))
    ax.set_xlim(-.4,n+9.3)
    bg.style_axes(ax,grid='both',ylim=(lo,hi+.15))
    return bg.finish(cv,handles,labels)
