"""Read frozen export-level evidence and plot it; no estimator or data fetcher."""
from pathlib import Path
from datetime import datetime, timezone
import base64
import hashlib
import json
import zlib

import numpy as np
import pandas as pd


def read(notebook, output):
    notebook, output = Path(notebook), Path(output)
    snapshot = json.loads(notebook.read_text(encoding='utf-8'))['metadata']['export_level_snapshot']
    payload = zlib.decompress(base64.b64decode(snapshot['payload']))
    if hashlib.sha256(payload).hexdigest() != snapshot['sha256']:
        raise ValueError('Embedded export evidence digest differs')
    saved = output / ('reading_' + snapshot['sha256'][:16])
    saved.mkdir(parents=True, exist_ok=True)
    for name, encoded in json.loads(payload).items():
        destination = (saved/name).resolve()
        if not destination.is_relative_to(saved.resolve()):
            raise ValueError('Evidence path escapes report directory')
        data = base64.b64decode(encoded)
        if destination.exists() and destination.read_bytes() != data:
            raise ValueError(f'Existing evidence differs: {name}')
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    forecasts = pd.read_csv(saved/'cpi_forecasts.csv')
    paths = pd.read_csv(saved/'export_growth_paths.csv', index_col=0)
    levels = pd.read_csv(saved/'export_level_paths_percent.csv', index_col=0)
    gate = json.loads((saved/'gate.json').read_text(encoding='utf-8'))
    assumptions = json.loads((saved/'assumptions.json').read_text(encoding='utf-8'))
    expected = {f'level_minus{amount}_{duration}q' for amount in (5,10) for duration in (2,4,8)}
    if set(forecasts.scenario) != expected | {'baseline'} or len(forecasts) != 70:
        raise ValueError('Expected baseline and six ten-quarter CPI forecasts')
    if set(paths.columns) != expected or paths.shape != (10,6):
        raise ValueError('Expected six finite input paths')
    quarters = pd.period_range('2026Q3', periods=10, freq='Q').astype(str).tolist()
    if paths.index.tolist() != quarters or not np.all(paths.iloc[0] == 0):
        raise ValueError('Q3 reference or forecast dates differ')
    for amount in (5,10):
        for duration in (2,4,8):
            name = f'level_minus{amount}_{duration}q'
            expected_level = np.zeros(10)
            expected_level[1:1+duration] = -amount
            np.testing.assert_allclose(levels[name], expected_level, atol=1e-12)
            implied = 100*(np.cumprod((1+paths[name].to_numpy()/100)**.25)-1)
            np.testing.assert_allclose(implied, expected_level, atol=1e-12)
    values = forecasts[['q05','median','q95']].to_numpy()
    if not np.isfinite(values).all() or not (forecasts.q05 <= forecasts['median']).all() or not (forecasts['median'] <= forecasts.q95).all():
        raise ValueError('Invalid CPI interval')
    baseline = forecasts[forecasts.scenario.eq('baseline')].set_index('quarter')
    for name in expected:
        d = forecasts[forecasts.scenario.eq(name)].set_index('quarter')
        if d.index.tolist() != quarters:
            raise ValueError('Forecast calendar differs')
        np.testing.assert_array_equal(d.loc['2026Q3',['q05','median','q95']],baseline.loc['2026Q3',['q05','median','q95']])
    if assumptions['slide_duration'] != 8 or 'United States' not in assumptions['exports']:
        raise ValueError('Slide duration or export destination differs')
    checks = dict(snapshot_sha256=snapshot['sha256'], scenarios=7, export_destination='United States',
                  q3_observation_used=False, slide_duration_quarters=8,
                  derived_effect_gate_passed=gate['derived_effect_gate_passed'],
                  no_downloads=True, no_estimation=True)
    pd.DataFrame([dict(created_utc=datetime.now(timezone.utc).isoformat(), **checks)]).to_csv(saved/'results_log.csv', index=False)
    return saved, checks


def plot_cpi(saved, duration=8):
    import matplotlib.pyplot as plt
    saved = Path(saved)
    if duration not in (2,4,8):
        raise ValueError('Duration must be 2, 4 or 8 quarters')
    forecasts, history = pd.read_csv(saved/'cpi_forecasts.csv'), pd.read_csv(saved/'cpi_history.csv')
    history = history[history.quarter.ge('2024Q1')]
    n = len(history)
    x = np.arange(n,n+10)
    fig, axes = plt.subplots(1,3,figsize=(14,5),sharey=True,constrained_layout=True)
    cases = [('baseline','Baseline','#2D728F'),
             (f'level_minus5_{duration}q','US-export level -5%','#B87428'),
             (f'level_minus10_{duration}q','US-export level -10%','#AB3428')]
    for ax,(key,title,color) in zip(axes,cases):
        d = forecasts[forecasts.scenario.eq(key)]
        baseline = forecasts[forecasts.scenario.eq('baseline')]
        ax.plot(np.arange(n),history.cpi_yoy_percent,color='#34495e',lw=2,label='Observed')
        ax.fill_between(x,d.q05,d.q95,color=color,alpha=.14,lw=0,label='90% interval')
        ax.plot(np.r_[n-1,x],np.r_[history.cpi_yoy_percent.iloc[-1],d['median']],color=color,lw=2,label='Forecast median')
        if key != 'baseline':
            ax.plot(x,baseline['median'],color='#2D728F',lw=1.3,ls='--',label='Baseline median')
        ax.axvline(n-.5,color='#999999',ls=':',lw=.8)
        ax.axvline(n+1,color='#AB3428',ls=':',lw=.8)
        ax.axhline(2,color='#777777',ls=':',lw=.8)
        ax.set_title(title,fontweight='bold')
        ax.grid(axis='y',alpha=.15)
        ax.spines[['top','right']].set_visible(False)
        ax.set_xticks([0,n+1,n+5,n+9],['2024Q1','2026Q4','2027Q4','2028Q4'],rotation=25)
        ax.legend(frameon=False,fontsize=8,loc='upper left')
    axes[0].set_ylabel('Headline CPI inflation (year-over-year, %)')
    end = str(pd.Period('2026Q4',freq='Q')+duration-1)
    fig.suptitle(f'Canada-to-US nominal exports: level scenarios for {duration} quarters\nLower export levels from 2026Q4 through {end}, then full recovery',fontsize=14)
    return fig


def plot_cpi_comparison(saved, duration=8):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    if duration not in (2,4,8):
        raise ValueError('Duration must be 2, 4 or 8 quarters')
    saved = Path(saved)
    forecasts = pd.read_csv(saved/'cpi_forecasts.csv')
    history = pd.read_csv(saved/'cpi_history.csv')
    history = history[history.quarter.ge('2023Q3')]
    n = len(history)
    x = np.arange(n,n+10)
    fig,ax = plt.subplots(figsize=(10,5.6),constrained_layout=True)
    ax.axvspan(n-.5,n+9.3,color='#E2EEF2',lw=0,zorder=.5)
    ax.text((n-.5+n+9.3)/2,.98,'Forecast',transform=ax.get_xaxis_transform(),
            ha='center',va='top',style='italic',color='#5B6B75')
    for key,label,color in [('baseline','Baseline','#8A949B'),
                             (f'level_minus5_{duration}q','-5%','#F49E4C'),
                             (f'level_minus10_{duration}q','-10%','#2D728F')]:
        d = forecasts[forecasts.scenario.eq(key)]
        ax.plot(np.r_[n-1,x],np.r_[history.cpi_yoy_percent.iloc[-1],d['median']],
                color=color,lw=2.3,label=label,zorder=3)
    ax.plot(np.arange(n),history.cpi_yoy_percent,color='#143340',lw=2.3,zorder=4)
    ax.axhline(2,color='#777777',ls='--',lw=1)
    calendar = history.quarter.tolist()+forecasts[forecasts.scenario.eq('baseline')].quarter.tolist()
    ticks = [i for i,q in enumerate(calendar) if q.endswith('Q1')]
    ax.set_xticks(ticks,[calendar[i][:4] for i in ticks])
    ax.set_ylabel('CPI inflation, year over year')
    ax.set_yticks([1,2,3,4])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value,pos:f'{value:.0f}%'))
    ax.set_xlim(-.4,n+9.3);ax.set_ylim(1,4.15)
    ax.grid(alpha=.2);ax.spines[['top','right']].set_visible(False)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.09),ncol=3,frameon=False)
    fig.suptitle('US Export Shock Scenarios',fontweight='bold',fontsize=19,color='#143340')
    return fig
