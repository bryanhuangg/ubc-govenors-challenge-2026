"""Absolute CPI baseline and finite US-export level scenarios from saved draws."""
from pathlib import Path
import hashlib
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1]/'data'
TITLE = 'US-export level scenarios for headline inflation'
SUBTITLE = 'Canadian exports to the US fall 5% or 10% for eight quarters from 2026Q4, then recover in 2028Q4'
SOURCE = 'Source: Statistics Canada 12-10-0127-01 (v1001838700), BoC headline CPI, team p8 SBVAR-X.'
NOTES = '90% posterior intervals. Sample ends 2026Q2. All draws retained, including 50.9% unstable draws.'


@chart('export_level_cpi')
def export_level_cpi(mode='slide', figsize=None):
    meta = json.loads((DATA/'export_level_cpi_2026-10-14.json').read_text(encoding='utf-8'))
    for name,digest in meta['files_sha256_lf'].items():
        if hashlib.sha256((DATA/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest() != digest:
            raise ValueError(f'Frozen export-slide data differs: {name}')
    forecasts = pd.read_csv(DATA/'export_level_cpi_2026-10-14.csv')
    history = pd.read_csv(DATA/'export_level_cpi_history_2026-10-14.csv')
    history = history[history.quarter.ge('2024Q1')]
    cases = [('baseline','Baseline',bg.P['primary']),
             ('level_minus5_8q','US-export level -5%',bg.P['series'][1]),
             ('level_minus10_8q','US-export level -10%',bg.P['series'][2])]
    assert meta['slide_duration_quarters'] == 8 and meta['export_destination'] == 'United States'
    assert len(forecasts)==70 and len(history)==10
    labels = ['Observed','Forecast median','Baseline median']
    cv = bg.make_canvas(title=TITLE,subtitle=SUBTITLE,source=SOURCE,notes=NOTES,
                        mode=mode,figsize=figsize,legend_labels=labels,xlabel=True)
    cv.axes[0].remove()
    cv.gs.update(top=cv.gs.top-.30/cv.fig.get_figheight())
    grid = cv.gs[0].subgridspec(1,3,wspace=.16)
    cv.axes = [cv.fig.add_subplot(grid[0,k]) for k in range(3)]
    cv.parts['axes'] = cv.axes
    n = len(history)
    x = np.arange(n,n+10)
    baseline = forecasts[forecasts.scenario.eq('baseline')]
    shown = forecasts[forecasts.scenario.isin([c[0] for c in cases])]
    lo = np.floor(min(shown.q05.min(),history.cpi_yoy_percent.min()))
    hi = np.ceil(max(shown.q95.max(),history.cpi_yoy_percent.max()))
    for i,(ax,(key,title,color)) in enumerate(zip(cv.axes,cases)):
        d = forecasts[forecasts.scenario.eq(key)]
        assert len(d)==10 and np.isfinite(d[['q05','median','q95']]).all().all()
        ax.plot(np.arange(n),history.cpi_yoy_percent,color=bg.P['ink'],lw=bg.line_width(mode))
        ax.fill_between(x,d.q05,d.q95,color=color,alpha=.14,lw=0)
        ax.plot(np.r_[n-1,x],np.r_[history.cpi_yoy_percent.iloc[-1],d['median']],color=color,lw=bg.line_width(mode))
        if key!='baseline':
            ax.plot(x,baseline['median'],color=bg.P['primary'],ls='--',lw=bg.line_width(mode)*.75)
        ax.axvline(n-.5,color=bg.N('muted'),ls=':',lw=.7)
        ax.axvline(n+1,color=bg.N('muted'),ls=':',lw=.7)
        ax.axhline(2,color=bg.N('muted'),ls=':',lw=.7)
        ax.set_title(title,loc='left',fontweight='bold',fontsize=bg.F('title',cv.scale),color=bg.P['ink'])
        ax.set_xticks([0,n+1,n+5,n+9],['2024Q1','2026Q4','2027Q4','2028Q4'])
        ax.tick_params(axis='x',labelsize=bg.F('tick',cv.scale)*.85,rotation=25)
        if i==0:
            ax.set_ylabel('Headline CPI inflation (y/y, %)')
        else:
            ax.tick_params(labelleft=False)
        ax.set_xlim(-.3,n+9.3)
        bg.style_axes(ax,grid='y',ylim=(lo,hi))
    handles = [plt.Line2D([0],[0],color=bg.P['ink'],lw=bg.line_width(mode)),
               plt.Line2D([0],[0],color=bg.N('muted'),lw=bg.line_width(mode)),
               plt.Line2D([0],[0],color=bg.P['primary'],ls='--',lw=bg.line_width(mode))]
    return bg.finish(cv,handles,labels)
