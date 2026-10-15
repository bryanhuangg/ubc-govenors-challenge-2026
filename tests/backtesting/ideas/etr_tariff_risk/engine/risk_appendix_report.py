"""Replay saved summaries for the export-risk presentation and ETR appendix."""
from pathlib import Path
from datetime import datetime, timezone
import base64
import hashlib
import json
import zlib

import numpy as np
import pandas as pd

OUTCOMES = [('GDP_GROWTH', 'GDP growth', 'Annualized q/q, pp'),
            ('CPI_TOTAL', 'CPI inflation', 'Year-over-year, pp'),
            ('UNEMP', 'Unemployment', 'Percentage points'),
            ('POLICY_RATE', 'Policy rate', 'Percentage points'),
            ('USDCAD', 'USD/CAD', '100 log units')]
COLORS = ['#F49E4C', '#2D728F', '#8E62B8']
MEASURES = [('Aggregate ETR', '#2D728F'), ('Fixed 2024 weights', '#AB3428')]


def read(notebook, output):
    snapshot = json.loads(Path(notebook).read_text(encoding='utf-8'))['metadata']['risk_appendix_snapshot']
    payload = zlib.decompress(base64.b64decode(snapshot['payload']))
    if hashlib.sha256(payload).hexdigest() != snapshot['sha256']:
        raise ValueError('Appendix evidence digest differs')
    saved = Path(output) / ('reading_' + snapshot['sha256'][:16])
    saved.mkdir(parents=True, exist_ok=True)
    for name, encoded in json.loads(payload).items():
        dest = (saved / name).resolve()
        if not dest.is_relative_to(saved.resolve()):
            raise ValueError('Evidence path escapes the report directory')
        data = base64.b64decode(encoded)
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError(f'Existing evidence differs: {name}')
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    expected = {f'level_minus{a}_{d}q' for a in (5, 10) for d in (2, 4, 8)}
    dates = pd.period_range('2026Q3', periods=10, freq='Q').astype(str).tolist()
    forecasts = pd.read_csv(saved / 'export_forecasts.csv')
    if len(forecasts) != 140 or set(forecasts.variable) != {'GDP_GROWTH', 'CPI_TOTAL'}:
        raise ValueError('Expected seven ten-quarter forecasts for CPI and GDP')
    for variable, group in forecasts.groupby('variable'):
        if set(group.scenario) != expected | {'baseline'}:
            raise ValueError('Missing export-level forecast case')
        baseline = group[group.scenario.eq('baseline')].set_index('quarter')
        for _, case in group.groupby('scenario', sort=False):
            if case.quarter.tolist() != dates:
                raise ValueError('Forecast dates differ')
            np.testing.assert_array_equal(case.iloc[0][['q05', 'median', 'q95']].to_numpy(),
                                          baseline.loc['2026Q3', ['q05', 'median', 'q95']].to_numpy())
    levels = pd.read_csv(saved / 'export_level_paths_percent.csv', index_col=0)
    growth = pd.read_csv(saved / 'export_growth_paths.csv', index_col=0)
    for a in (5, 10):
        for d in (2, 4, 8):
            key = f'level_minus{a}_{d}q'
            path = np.zeros(10)
            path[1:1+d] = -a
            np.testing.assert_allclose(levels[key], path, atol=1e-12)
            np.testing.assert_allclose(100 * (np.cumprod((1 + growth[key] / 100)**.25) - 1), path, atol=1e-12)
    effects = pd.read_csv(saved / 'export_paired_effects.csv')
    if len(effects) != 360 or set(effects.scenario) != expected:
        raise ValueError('Expected all six export cases and all six equations')
    np.testing.assert_allclose(effects[effects.quarter.eq('2026Q3')][['q05', 'median', 'q95']], 0, atol=0)
    alternative = pd.read_csv(saved / 'growth_alternative_effects.csv')
    alternative_levels = pd.read_csv(saved / 'growth_alternative_level_paths.csv', index_col=0)
    if len(alternative) != 180 or set(alternative.scenario) != {'growth_2q', 'growth_4q', 'growth_8q'}:
        raise ValueError('Finite growth alternative coverage differs')
    for d in (2, 4, 8):
        count = np.clip(np.arange(10), 0, d)
        np.testing.assert_allclose(alternative_levels[f'growth_{d}q'], 100 * (.9**(count/4) - 1), atol=1e-12)
    responses = pd.read_csv(saved / 'etr_responses.csv')
    if len(responses) != 2380 or responses.configuration.nunique() != 10:
        raise ValueError('ETR configuration coverage differs')
    np.testing.assert_allclose(responses[responses.variable.eq('ETR') & responses.horizon.eq(0)][['q05', 'median', 'q95']], 1, atol=1e-12)
    for df in (forecasts, effects, alternative, responses):
        q = df[['q05', 'median', 'q95']].to_numpy()
        if not np.isfinite(q).all() or (q[:, 0] > q[:, 1]).any() or (q[:, 1] > q[:, 2]).any():
            raise ValueError('Invalid pointwise summary interval')
    diagnostics = pd.read_csv(saved / 'etr_configuration_diagnostics.csv')
    innovations = diagnostics[diagnostics.key.str.startswith('seven_')]
    if len(innovations) != 20 or not innovations.diagnostic_gate_passed.all():
        raise ValueError('ETR final computational gate differs')
    gate = json.loads((saved / 'export_gate.json').read_text(encoding='utf-8'))
    if not gate['derived_effect_gate_passed']:
        raise ValueError('Export derived-effect gate failed')
    checks = dict(snapshot_sha256=snapshot['sha256'], q3_observation_used=False,
                  export_draws=20000, export_cases=6, etr_final_configurations=20,
                  export_effect_gate_passed=True, etr_computational_gates_passed=True,
                  no_downloads=True, no_estimation=True)
    log = dict(executed_utc=datetime.now(timezone.utc).isoformat(), notebook=Path(notebook).name, **checks)
    pd.DataFrame([log]).to_csv(saved / 'results_log.csv', index=False)
    return saved, checks


def _style():
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Verdana', 'DejaVu Sans'],
                         'font.weight': 'bold', 'axes.labelweight': 'bold', 'axes.titleweight': 'bold', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'figure.facecolor': 'white'})


def plot_forecast(saved, variable='CPI_TOTAL', duration=8, intervals=False, display_end=None):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    if variable not in ('CPI_TOTAL', 'GDP_GROWTH') or duration not in (2, 4, 8):
        raise ValueError('Unknown outcome or duration')
    _style()
    saved = Path(saved)
    df = pd.read_csv(saved / 'export_forecasts.csv')
    df = df[df.variable.eq(variable)]
    if display_end is not None:
        df = df[df.quarter.le(display_end)]
    history = pd.read_csv(saved / 'export_history.csv')
    history = history[history.quarter.ge('2023Q3')]
    n = len(history)
    horizon = df[df.scenario.eq('baseline')].shape[0]
    x = np.arange(n, n+horizon)
    fig, ax = plt.subplots(figsize=(11, 5.6), constrained_layout=True)
    ax.axvspan(n-.5, n+horizon-.7, color='#E2EEF2', lw=0)
    for key, label, color in [('baseline', 'Baseline', '#8A949B'),
                              (f'level_minus5_{duration}q', '-5%', COLORS[0]),
                              (f'level_minus10_{duration}q', '-10%', COLORS[1])]:
        d = df[df.scenario.eq(key)]
        if intervals:
            ax.fill_between(x, d.q05, d.q95, color=color, alpha=.10, lw=0)
        ax.plot(np.r_[n-1, x], np.r_[history[variable].iloc[-1], d['median']], lw=2.2, color=color, label=label)
    ax.plot(np.arange(n), history[variable], color='#143340', lw=2.2)
    ax.axhline(2 if variable == 'CPI_TOTAL' else 0, color='#777777', ls='--', lw=.8)
    ax.axvline(n+1, color='#7C878D', ls=':', lw=1)
    ax.text(n+1, .97, 'Initial impact: 2026Q4', transform=ax.get_xaxis_transform(),
            ha='center', va='top', color='#5B6B75', fontsize=9)
    calendar = history.quarter.tolist() + df[df.scenario.eq('baseline')].quarter.tolist()
    ticks = [i for i, q in enumerate(calendar) if q.endswith('Q1')]
    ax.set_xticks(ticks, [calendar[i][:4] for i in ticks])
    units = 'CPI inflation, year over year (%)' if variable == 'CPI_TOTAL' else 'Real GDP growth, annualized q/q (%)'
    ax.set_ylabel(units)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}%'))
    ax.set_xlim(-.4, n+horizon-.7)
    if not intervals:
        ax.set_ylim((1, 4.15) if variable == 'CPI_TOTAL' else (-4.2, 4.15 if display_end else 7.3))
    ax.grid(alpha=.2)
    ax.legend(ncol=3, frameon=False, loc='upper center', bbox_to_anchor=(.5, -.08))
    ax.set_title(f'US export levels: baseline, -5%, -10% for {duration} quarters', fontweight='bold')
    if display_end:
        ax.set_xlabel(f'Forecast shown through {display_end}; eight-quarter shock unchanged')
    return fig


def plot_effects(saved, duration=8, amount=None, growth=False):
    """Five macro outcomes and the input level gap, always relative to baseline."""
    import matplotlib.pyplot as plt
    _style()
    saved = Path(saved)
    df = pd.read_csv(saved / ('growth_alternative_effects.csv' if growth else 'export_paired_effects.csv'))
    levels = pd.read_csv(saved / ('growth_alternative_level_paths.csv' if growth else 'export_level_paths_percent.csv'), index_col=0)
    if growth:
        keys = [(f'growth_{d}q', f'{d} quarters', c) for d, c in zip((2, 4, 8), COLORS)]
    elif amount is not None:
        keys = [(f'level_minus{amount}_{d}q', f'{d} quarters', c) for d, c in zip((2, 4, 8), COLORS)]
    else:
        keys = [(f'level_minus{a}_{duration}q', f'-{a}%', c) for a, c in zip((5, 10), COLORS)]
    fig, axes = plt.subplots(2, 3, figsize=(14, 8), constrained_layout=True)
    for ax, (var, title, units) in zip(axes.flat, OUTCOMES):
        for key, label, color in keys:
            d = df[df.scenario.eq(key) & df.variable.eq(var)]
            ax.fill_between(np.arange(10), d.q05, d.q95, color=color, alpha=.10, lw=0)
            ax.plot(np.arange(10), d['median'], color=color, lw=2, label=label)
        ax.axhline(0, color='#777777', lw=.7)
        ax.set_title(title)
        ax.set_ylabel(units)
        ax.set_xticks([0, 1, 5, 9], ['2026Q3', '2026Q4', '2027Q4', '2028Q4'], rotation=25)
        ax.grid(alpha=.15)
    ax = axes.flat[-1]
    for key, label, color in keys:
        ax.step(np.arange(10), levels[key], where='post', color=color, label=label, lw=2)
    ax.set_title('Nominal export level vs baseline')
    ax.set_ylabel('% difference')
    ax.set_xticks([0, 1, 5, 9], ['2026Q3', '2026Q4', '2027Q4', '2028Q4'], rotation=25)
    ax.grid(alpha=.15)
    axes.flat[0].legend(frameon=False)
    title = 'Annualized export growth -10 pp, then baseline growth' if growth else 'Export level decline, then full level recovery'
    fig.suptitle(title + '\nPaired response medians and 90% pointwise intervals', fontweight='bold')
    return fig


def plot_etr(saved, stationary=False):
    import matplotlib.pyplot as plt
    _style()
    df = pd.read_csv(Path(saved) / 'etr_responses.csv')
    configuration = 'seven_main_p2_ETR_' + ('stationary' if stationary else 'randomwalk')
    fig, axes = plt.subplots(2, 3, figsize=(14, 8), constrained_layout=True)
    for ax, (var, title, units) in zip(axes.flat, OUTCOMES + [('ETR', 'ETR', 'Percentage points')]):
        for measure, color in MEASURES:
            d = df[df.configuration.eq(configuration) & df.measurement.eq(measure) & df.variable.eq(var)].sort_values('horizon')
            ax.fill_between(d.horizon, d.q05, d.q95, color=color, alpha=.10, lw=0)
            ax.fill_between(d.horizon, d.q16, d.q84, color=color, alpha=.14, lw=0)
            ax.plot(d.horizon, d['median'], color=color, lw=2, label=measure)
        ax.axhline(0, color='#777777', lw=.7)
        ax.set_title(title)
        ax.set_ylabel(units)
        ax.set_xlabel('Quarters after innovation')
        ax.grid(alpha=.15)
    axes.flat[0].legend(frameon=False)
    fig.suptitle(f'ETR +1 pp innovation: p2 main order, {"zero" if stationary else "one"} own-lag prior mean\nAll draws retained. Shading: 68% and 90% pointwise intervals', fontweight='bold')
    return fig


def plot_sensitivity(saved, variable):
    import matplotlib.pyplot as plt
    _style()
    df = pd.read_csv(Path(saved) / 'etr_responses.csv')
    title, units = next((t, u) for v, t, u in OUTCOMES if v == variable)
    fig, axes = plt.subplots(3, 3, figsize=(14, 10), constrained_layout=True)
    for row, (order, label) in enumerate([('main', 'Main order'), ('etr_first', 'ETR first'), ('fx_before_etr', 'FX before ETR')]):
        for col, lag in enumerate((1, 2, 4)):
            ax = axes[row, col]
            key = f'seven_{order}_p{lag}_ETR_randomwalk'
            for measure, color in MEASURES:
                d = df[df.configuration.eq(key) & df.measurement.eq(measure) & df.variable.eq(variable)].sort_values('horizon')
                ax.fill_between(d.horizon, d.q05, d.q95, color=color, alpha=.10, lw=0)
                ax.plot(d.horizon, d['median'], color=color, lw=1.7, label=measure)
            ax.axhline(0, color='#777777', lw=.7)
            ax.set_title(f'{label}, p{lag}')
            ax.set_ylabel(units)
            ax.set_xlabel('Quarters after innovation')
            ax.grid(alpha=.15)
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle(f'ETR +1 pp innovation: {title}\nAll order/lag choices, both ETR measures, 90% pointwise intervals', fontweight='bold')
    return fig


def plot_appendix(saved):
    import matplotlib.pyplot as plt
    _style()
    saved = Path(saved)
    etr = pd.read_csv(saved / 'etr_responses.csv')
    forecasts = pd.read_csv(saved / 'export_forecasts.csv')
    fig, axes = plt.subplots(2, 3, figsize=(14, 8), constrained_layout=True)
    for ax, (var, title, units) in zip(axes.flat, OUTCOMES):
        for measure, color in MEASURES:
            d = etr[etr.configuration.eq('seven_main_p2_ETR_randomwalk') &
                    etr.measurement.eq(measure) & etr.variable.eq(var)].sort_values('horizon')
            ax.plot(d.horizon, d['median'], color=color, lw=2, label=measure)
            ax.plot(d.horizon, d.q05, color=color, lw=.8, ls='--')
            ax.plot(d.horizon, d.q95, color=color, lw=.8, ls='--')
        ax.axhline(0, color='#999999', lw=.7)
        ax.set_title('ETR: ' + title)
        ax.set_ylabel(units)
        ax.set_xlabel('Quarters after innovation')
        ax.grid(alpha=.15)
    axes.flat[0].legend(frameon=False, fontsize=8)
    ax = axes.flat[5]
    for key, label, color in [('baseline', 'Baseline', '#8A949B'),
                              ('level_minus5_8q', '-5%', '#F49E4C'),
                              ('level_minus10_8q', '-10%', '#2D728F')]:
        d = forecasts[forecasts.variable.eq('GDP_GROWTH') & forecasts.scenario.eq(key) & forecasts.quarter.le('2028Q2')]
        ax.plot(np.arange(len(d)), d['median'], color=color, lw=2, label=label)
    ax.axhline(0, color='#999999', lw=.7)
    ax.set_title('Exports: GDP growth')
    ax.set_ylabel('Annualized q/q, %')
    ax.set_xticks([0, 1, 5, 7], ['2026Q3', '2026Q4', '2027Q4', '2028Q2'], rotation=20)
    ax.legend(frameon=False, ncol=3, fontsize=8)
    ax.grid(alpha=.15)
    fig.suptitle('Tariff and export risk scenarios\nETR +1 pp innovation, p2. Export levels -5% / -10% for eight quarters from 2026Q4.', fontweight='bold')
    return fig


def slide_packet(saved):
    saved = Path(saved)
    main = json.loads((saved / 'main_slide_data.json').read_text(encoding='utf-8'))
    def records(name):
        frame = pd.read_csv(saved / name)
        return frame.astype(object).where(frame.notna(), None).to_dict('records')
    return dict(main=main, forecasts=records('export_forecasts.csv'),
                levels=records('export_level_paths_percent.csv'),
                export_effects=records('export_paired_effects.csv'),
                etr_responses=records('etr_responses.csv'),
                provenance=json.loads((saved / 'provenance.json').read_text(encoding='utf-8')),
                notes=json.loads((saved / 'slide_notes.json').read_text(encoding='utf-8')))
