"""Tariff risk page: saved original-team p8 paired scenario responses.

No fit, download, or exposure chart is built here. Calibration and diagnostics
are in the executed October 14 notebook; the scientific intervals are retained.
"""
from pathlib import Path
import hashlib
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1] / 'data'
TITLE = 'Tariff escalation adds downside growth risk; inflation effects remain uncertain'
SUBTITLE = 'Conditional p8 scenarios from 2026Q4; fixed 2024 trade weights; changes relative to reference'
SOURCE = 'Source: US Census; BoC weighting methodology; team SBVAR and explicitly stated ETR calibration assumptions.'
NOTES = 'Medians and 90% posterior intervals; calibration fixed. All draws retained, including unstable draws.'
BODY = ('Escalation lowers the GDP-growth median, while CPI intervals span both directions. '
        'Monitor inflation expectations, tariff implementation and labour-market conditions.')


@chart('tariff_risk_scenarios')
def tariff_risk_scenarios(mode='slide', figsize=None):
    frame = pd.read_csv(DATA/'tariff_risk_p8_2026-10-14.csv')
    metadata = json.loads((DATA/'tariff_risk_p8_2026-10-14.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((DATA/'tariff_risk_p8_2026-10-14.csv').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==metadata['slide_csv_sha256_lf']
    required = {'variable','scenario','horizon','median','q05','q95','delta_ETR_pp'}
    assert required <= set(frame.columns)
    assert len(frame)==40 and np.isfinite(frame[['median','q05','q95']]).all().all()
    assert (frame.q05<=frame['median']).all() and (frame['median']<=frame.q95).all()
    labels = [f"{label} ({metadata['policy_input_deltas'][scenario]:+.2f}pp ETR)"
              for scenario,label in [('escalation','Escalation'),('de_escalation','De-escalation')]]
    cv = bg.make_canvas(title=TITLE,subtitle=SUBTITLE,source=SOURCE,notes=NOTES,
                        mode=mode,figsize=figsize,legend_labels=labels,xlabel=True)
    cv.axes[0].remove()
    cv.gs.update(top=cv.gs.top-.32/cv.fig.get_figheight())
    grid = cv.gs[0].subgridspec(1,2,wspace=.27)
    cv.axes = [cv.fig.add_subplot(grid[0,k]) for k in range(2)]
    cv.parts['axes'] = cv.axes
    colors = [bg.P['series'][2],bg.P['primary']]
    handles = []
    for ax,variable,title in zip(cv.axes,['GDP_GROWTH','CPI_TOTAL'],['GDP growth','CPI inflation']):
        for scenario,color in zip(['escalation','de_escalation'],colors):
            d = frame[(frame.variable==variable)&(frame.scenario==scenario)].sort_values('horizon')
            assert len(d)==10 and (d.horizon.to_numpy()==np.arange(10)).all()
            ax.fill_between(d.horizon,d.q05,d.q95,color=color,alpha=.12,linewidth=0)
            ax.plot(d.horizon,d['median'],color=color,lw=bg.line_width(mode),zorder=3)
        ax.set_title(title,loc='left',fontweight='bold',fontsize=bg.F('title',cv.scale),color=bg.P['ink'])
        ax.set_ylabel('Change vs reference (pp)',labelpad=6)
        ax.set_xticks([0,3,6,9],['2026Q3','2027Q2','2028Q1','2028Q4'])
        ax.set_xlim(-.15,9.15)
        bg.style_axes(ax,grid='y')
    for color in colors:
        handles.append(plt.Line2D([0],[0],color=color,lw=bg.line_width(mode)))
    return bg.finish(cv,handles,labels)
