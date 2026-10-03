# Model Testing Framework

A shared harness for backtesting candidate VAR/BVAR/SVAR/SBVAR/VARX specs against a
fixed slate of naive benchmarks and the Bank's own MPR forecasts, forecasting
**Total CPI 8 quarters ahead**. Every run appends to one CSV log
(`reports/backtesting/results_log.csv`, gitignored) — there's no pass/fail verdict, just
numbers for the team to filter and compare. This doc is the "how do I use it"
companion to the code; see each module's docstring for implementation detail.

## 0. Does it work?

Open [`notebooks/examples/backtesting_smoke_test.ipynb`](../../notebooks/examples/backtesting_smoke_test.ipynb)
and run it top to bottom. It backtests the worked example on synthetic data and on
a real CPI / policy-rate panel, writing to a scratch log rather than the shared one.
[`examples/example_var_model.py`](examples/example_var_model.py) is the same run as
a script.

## 1. Setup

From the repo root, with the project's `.venv` active:

```bash
pip install -e ".[dev]"
```

This installs `statsmodels` and `scipy` (added for this framework — AR/VAR
fitting and the Diebold-Mariano test's Newey-West variance) alongside the
existing `pandas`/`numpy`/`matplotlib`/`requests`.

## 2. Preparing the input panel

The framework does **not** fetch or clean raw StatCan/Valet data — that's a
separate data-pipeline step, using the existing fetchers in
[`src/helpers/data.py`](../../src/helpers/data.py). What it expects
is an **analysis-ready quarterly panel**: either

- a `pandas.DataFrame` with a quarterly `DatetimeIndex` and one column per
  variable name, or
- a CSV with a `date` column plus one column per variable.

The first column you list in a `ModelSpec.variables` is always the forecast
target (Total CPI — call the column `CPI_TOTAL` by convention). The framework
trims the panel to the common window where every requested variable is
non-null, and reports that as `data_range` (in quarters) in every CSV row —
this is the "adjusts based on the range of available data" behavior.

## 3. Defining a candidate model — `ModelSpec`

`ModelSpec` is deliberately strict about metadata but flexible about how a
model actually fits: you hand it a plain `fit(train_df) -> FittedModel`
callable, so it can wrap whatever code you've already written (a statsmodels
`VAR`/`VARMAX`, a hand-rolled BVAR, anything) as long as the fitted object
exposes one method: `.forecast(horizon) -> np.ndarray` (the 1..horizon
forecast path for the target variable).

```python
from backtesting import ModelSpec, ModelType

def fit_my_var(train_df):
    ...  # fit however you like
    return fitted_thing  # must expose .forecast(horizon)

spec = ModelSpec(
    model_id="var_cpi_gdp_policyrate_l4",
    model_type=ModelType.VAR,
    variables=("CPI_TOTAL", "GDP_GROWTH", "POLICY_RATE"),
    lags=4,
    fit=fit_my_var,
)
```

Construction raises `ModelSpecError` immediately on anything inconsistent:
empty/duplicate variables, non-positive `lags`, a non-callable `fit`, or
using a field that doesn't belong to the declared `model_type`:

| Field | Only valid for | Notes |
|---|---|---|
| `exogenous` | `ModelType.VARX` | required (non-empty) for VARX, forbidden otherwise |
| `ordering` | `ModelType.SVAR`, `SBVAR` | must be a permutation of `variables` |
| `sign_restrictions` | `ModelType.SVAR`, `SBVAR` | `{variable: (lower, upper)}` (declared only; no estimator implements them yet) |
| `prior` | `ModelType.BVAR`, `SBVAR` | Minnesota prior hyperparameters, as a plain dict (see §3a) |

See [`examples/example_var_model.py`](examples/example_var_model.py) for a
complete worked example (including a synthetic panel, so it runs standalone).

### 3a. The estimators: bsvars, BVAR, vars

Estimators live in [`src/models/`](../../src/models/), not here. Three are
wired up, all run in R through a subprocess: `models.bsvars` (structural
Bayesian VAR), `models.bvar` (reduced-form Bayesian VAR, R package `BVAR`)
and `models.svar` (least-squares VAR / Cholesky SVAR, R package `vars`).
Each exposes `fit(...)` for notebooks and `make_fit(...)` for a spec.
[`notebooks/2026-09-24_model_ablation.ipynb`](../../notebooks/2026-09-24_model_ablation.ipynb)
races the three by lag length. The team's structural BVAR is estimated by the R package
[`bsvars`](https://github.com/bsvars/bsvars) (Gibbs sampler, lower-triangular
structural matrix so shocks are identified in column order, hierarchical
Minnesota-type prior with estimated shrinkage).
[`models/bsvars.py`](../../src/models/bsvars.py) runs
[`models/bsvars_fit.R`](../../src/models/bsvars_fit.R) in a subprocess and
reads its CSVs back. `bsvars.fit` gives forecasts and impulse responses for a
notebook; `bsvars.make_fit` gives the `fit` callable a spec needs:

```python
from backtesting import ModelSpec, ModelType
from models import bsvars

ORDER = ("BCPI", "OUTPUT_GAP", "UNEMP", "CPI_TRIM", "POLICY_RATE", "USDCAD")  # slow to fast
spec = ModelSpec(
    model_id="bsvars6_cpi_trim_lags4",
    model_type=ModelType.SBVAR,
    variables=("CPI_TRIM", "BCPI", "OUTPUT_GAP", "UNEMP", "POLICY_RATE", "USDCAD"),  # target first
    lags=4,
    ordering=ORDER,
    fit=bsvars.make_fit(4, ordering=ORDER, stationary=("OUTPUT_GAP", "UNEMP", "CPI_TRIM")),
)
```

`stationary` names the variables whose own-lag prior mean is zero rather
than a random walk (inflation rates, gaps, unemployment). `exogenous` names
columns that enter every equation but have no equation of their own (the X
in SVAR-X); the backtester holds them at their last value over the forecast
horizon, and `bsvars.fit` takes a scenario path instead. A spec with an
exogenous block is declared as `ModelType.VARX` (the fit closure carries the
structural ordering), since `ModelSpec` allows `ordering` and `exogenous`
on different model types. By default the
bridge standardises each series inside the window (bsvars' prior precision
ignores regressor scale) and returns the posterior median path (a few
explosive draws on a short window wreck the mean); `shrink` and
`hyper_s_AA` tighten the prior if needed. Each fold refits the sampler,
about two to three seconds on a 40-quarter window with 1000 draws, so a
lag ablation takes minutes, not seconds.
[`notebooks/2026-09-24_sbvar.ipynb`](../../notebooks/2026-09-24_sbvar.ipynb)
is the worked run: panel from `helpers.panel.build_panel`, IRFs, forecast,
lag ablation.

## 4. Configuring a run — `DataConfig` / `RunConfig`

```python
from backtesting import DataConfig, RunConfig, run_model_tests

data_config = DataConfig(panel=my_quarterly_df)
run_config = RunConfig()  # the full default slate - see table below
run_model_tests(spec, data_config, run_config)
```

`DataConfig` deliberately does *not* take `variables`/`exogenous` - which
columns a run needs is read straight from `spec.variables`/`spec.exogenous`
(`spec.all_series`), so there's only ever one place that says what a run
needs. (An earlier version of `DataConfig` took its own copy of the variable
list; nothing checked the two copies matched, which was a real bug for VARX
specs - fixed by removing the second copy rather than adding a check.)

`RunConfig` defaults to the framework's full slate; override only what you
need to change:

| Field | Default | Meaning |
|---|---|---|
| `benchmarks` | all 4 (§5) | which benchmarks to compare against |
| `metrics` | `RMSE, RMSFE, MASE, DM` | which metrics to compute |
| `test_methods` | `rolling_backtest, monte_carlo` | which test methods to run |
| `horizons` | `1..8` | forecast horizons, in quarters |
| `window` | **20** (5 years) | rolling-backtest training window *and* the `rolling_window_average` benchmark's averaging window (both fixed quarter counts, not a % of the dataset; both shrink gracefully — see §5/§6 — if less history is available) |
| `step` | 1 | quarters to advance the backtest origin between folds |
| `embargo` | 0 | quarters of training data dropped immediately before each forecast origin (§6) |
| `mc_draws` | 200 | Monte Carlo synthetic draws |
| `mc_null` | `"random_walk"` | null process for Monte Carlo (`"random_walk"` or `"ar_p"`) |
| `seasonal_period` | 4 | seasonality (quarterly data ⇒ 4) |
| `ar_lags` | 4 | lag order for the AR(p) benchmark (independent of your spec's own `lags`) |

### 4a. `quick_run` for notebooks

`run_model_tests` is the full slate and logs aggregates. A notebook comparing
many variants usually wants the rolling backtest only, a log it can throw
away, and the raw error of every fold so it can split folds after the fact:

```python
from backtesting import quick_run
qr = quick_run(spec, panel, window=40)            # benchmarks: no-change and AR(4)
qr.ratio("random_walk_seasonal")                  # model/benchmark RMSFE by horizon
qr.ratio("random_walk_seasonal", end="2019-12-31")  # selection folds only
qr.errors                                         # long: origin, horizon, source, error
```

Rows go to `reports/backtesting/quick_runs.csv` unless `log_path` says
otherwise (`None` logs nothing). `errors_to_csv` / `errors_from_csv` and
`ratio_from_errors` let a run be cached and re-scored without re-estimating.

### 4b. Ideas

`ideas/` holds one module per candidate idea: the variants it defines, how to
run them and how to score them, so a notebook is a thin layer of calls and
charts. The first is `ideas/variable_search.py`, the bounded greedy search
over the tracker variables behind
[`notebooks/2026-10-03_variable_search.ipynb`](../../notebooks/2026-10-03_variable_search.ipynb);
its rule is fixed in `notebooks/2026-10-03_assumptions.md`. The second,
`ideas/bsvar_grid.py`, runs the finalists in bsvars over activity measure,
expectations, lag length and foreign-block treatment
([`notebooks/2026-10-03_bsvar_grid.ipynb`](../../notebooks/2026-10-03_bsvar_grid.ipynb)).
Both take the scored target, cache folder and horizons per variant, and
`ideas/headline.py` re-runs them with total CPI as the target
([`notebooks/2026-10-03_headline_target.ipynb`](../../notebooks/2026-10-03_headline_target.ipynb)).

## 5. Benchmark models

| `benchmark` value | What it does |
|---|---|
| `random_walk_seasonal` | forecast = same quarter last year (season = `seasonal_period`) |
| `rolling_window_average` | forecast = flat mean of the last `window` quarters |
| `ar_p` | `statsmodels.tsa.ar_model.AutoReg(ar_lags)` on the target series alone |
| `boc_mpr` | looks up the Bank's own published forecast for that origin/horizon |

**`boc_mpr` needs data the repo doesn't have yet.** It reads
`data/raw/boc_mpr_forecasts.csv` with columns `origin_date, horizon,
forecast_value` — one row per (MPR publication date, quarters-ahead,
published CPI forecast) **relative to the true forecast origin**, regardless
of `embargo` (the framework internally re-aligns the lookup so `embargo`
doesn't change which `origin_date`/`horizon` you need to have populated —
just look up "the origin date the backtest is actually forecasting from" and
"how many quarters ahead," same as for every other benchmark). Until the team
populates that file, `boc_mpr` rows in the log will show
`metric_name="DATA_UNAVAILABLE"` rather than crashing the run — this is
intentional, not a bug.

## 6. Testing methods

### `rolling_backtest`

Walk-forward (not expanding-window): slides a fixed `window`-quarter training
window forward through the panel, refitting the candidate spec and every
benchmark at each origin, forecasting every configured horizon. **`embargo`**
drops the most recent `embargo` quarters *before each origin* from what the
models are trained on (the forecast origin itself doesn't move) — a cheap
guard against near-real-time data-revision leakage, on top of the framework's
overall policy of backtesting only against revised/available data (no
real-time vintage series — see §8, Known limitations). A `window` request
larger than the available history is shrunk automatically
(`min(window, data_range - 1)`).

The candidate spec and every benchmark are fit **independently** on each
fold — one benchmark erroring, or the candidate model itself failing to fit,
doesn't exclude that fold from any of the others. Each benchmark tracks two
separate counts, surfaced in a `DATA_UNAVAILABLE` row's `notes` if it never
succeeds on any fold: *skipped* (raised `BenchmarkDataUnavailable` — no data,
e.g. `boc_mpr` with no published forecast for that origin) vs. *errored*
(raised anything else — e.g. an interior NaN gap tripping statsmodels'
`MissingDataError`). If `window + embargo + max(horizons)` leaves no valid
fold origin at all, the run logs one `NO_VALID_FOLDS` row instead of a
misleading per-benchmark `DATA_UNAVAILABLE` row (see §7).

### `monte_carlo`

Fits a null process (`mc_null`) on the real target series, residual-bootstraps
`mc_draws` synthetic series, and re-evaluates the candidate spec on each —
asking "how often would this look like an edge under pure chance?" To keep
this tractable, each draw uses **one fixed train/holdout split** (not a full
rolling backtest per draw) — see §8 for why. `DM` doesn't apply to Monte
Carlo (it's a paired time-series test; Monte Carlo has one real-data draw
against many independent simulated draws, not paired time periods) — a
`NOT_APPLICABLE` row is logged instead of silently dropping it (§7).

### Test-method failure isolation

If an entire test method raises (a bug in the candidate spec's `fit`, or a
null-process fit failure), that failure is caught, logged as one
`TEST_METHOD_FAILED` row, and every *other* configured test method still
runs and logs its own rows — `run_model_tests` collects rows from every test
method before writing the log, so one method blowing up used to silently
discard rows the others had already produced.

## 7. Reading the CSV log

`results_log.csv` columns:

| Column | Meaning |
|---|---|
| `model_id`, `variables`, `data_range` | which spec, its variables (`\|`-joined), and how much history it had |
| `test_method` | `rolling_backtest` or `monte_carlo` |
| `benchmark` | which benchmark this row is measured against |
| `horizon` | forecast horizon in quarters — **`0` means "pooled across every configured horizon"** (used for the `RMSE` rows; `RMSFE` rows are always horizon ≥ 1) |
| `metric_name` | `RMSE`, `RMSFE`, `MASE`, `DM_statistic`, `DM_pvalue`, or one of the status sentinels below |
| `metric_value`, `benchmark_value` | the candidate's and the benchmark's value for that metric |
| `ratio_value` | `\|metric_value / benchmark_value\|` — < 1 means the candidate beat the benchmark. **NaN for DM and every status sentinel row** - it isn't a skill ratio there. |
| `run_timestamp`, `notes` | when the row was logged, and free-text context. Rolling-backtest metric rows say `folds fitted: model a/n, <benchmark> b/n`; DM rows say how many folds were paired. **Compare a model's RMSFE with a benchmark's only when both fitted the same folds**: a model that fails on hard windows is scored on the easy ones. |

**Diebold-Mariano rows are a special case.** DM doesn't produce a "candidate
value vs. benchmark's own value" pair the way RMSFE/MASE do — it produces one
test statistic and one p-value for the *comparison itself*. So each DM test
logs two rows: `DM_statistic` (`benchmark_value=0`, the null-hypothesis
value) and `DM_pvalue` (`benchmark_value=0.05`, the conventional significance
threshold) — both with `ratio_value` forced to `NaN` rather than computed
generically, since `|metric_value / benchmark_value|` would otherwise be a
meaningless number (e.g. "p-value ÷ 0.05") sitting in the same column as a
genuine skill ratio.

**Status sentinels** (`metric_name` values that aren't an actual metric —
`metric_value`/`benchmark_value`/`ratio_value` are all `NaN`, the real
information is in `notes`):

| `metric_name` | Logged when |
|---|---|
| `DATA_UNAVAILABLE` | a benchmark never had usable data on any attempted fold (`notes` breaks down how many folds were skipped for missing data vs. errored) |
| `NO_VALID_FOLDS` | `window + embargo + max(horizons)` leaves zero valid backtest origins for the available `data_range` — one row for the whole `rolling_backtest` run, not per benchmark |
| `NOT_APPLICABLE` | a requested metric doesn't structurally apply to a test method (currently: `DM` against `monte_carlo` — a paired time-series test doesn't fit a single real-data draw vs. many independent simulated draws) |
| `TEST_METHOD_FAILED` | an entire test method raised an exception (e.g. a bug in the candidate spec's `fit`); every other configured test method still runs and logs its own rows |

**Total models tested:** `total_models_tested()` (also exported from the
package) returns the count of distinct `model_id` values in the log — no
separate counter to keep in sync.

```python
from backtesting import read_log, total_models_tested

df = read_log()
print(total_models_tested())
```

## 8. Known limitations

- **Revised data only.** Backtests run against whatever's in the input panel
  today, not the as-first-published vintage. This is a known, accepted
  limitation (per the team's design decision), not something the framework
  tries to correct for — a model's backtest score is somewhat optimistic
  relative to a genuinely live deployment. `embargo` (§6) partially mitigates
  this for the most recent, most-likely-to-be-revised quarters, but doesn't
  eliminate it.
- **Monte Carlo simulates only the target series.** Other endogenous/exogenous
  variables a spec uses are held at their observed historical values in every
  synthetic draw — there's no joint data-generating process for the whole
  panel. This keeps the test tractable; it means the null test asks "could
  chance in the *target series* explain this," not "could chance in the whole
  system."
- **Monte Carlo uses one fixed split per draw**, not a full rolling backtest
  per draw (200 draws × a multi-fold walk-forward backtest each would be
  very expensive). `mc_draws` is a tunable knob if you want to trade
  precision for compute.
- **`boc_mpr` needs data that doesn't exist yet** — see §5.
- **MASE's scale denominator uses the whole panel, not a per-fold training
  slice.** The in-sample seasonal-naive MAE that MASE divides by is computed
  once from the full target series rather than separately for each backtest
  fold's training window. It only normalizes error *magnitude* (it never
  feeds into a forecast), so the leakage risk is minor, but it does mean
  early folds' MASE denominator technically reflects some later data.

## 9. Extending the framework

Benchmarks, metrics, and test methods are each in their own name → function
`Registry` (see [`registry.py`](engine/registry.py)).

**A new benchmark** (in [`benchmarks.py`](engine/benchmarks.py)): write a
`fit(train_df, target, **params) -> FittedBenchmark` function (an object with
`.forecast(horizon)`) and decorate it `@BENCHMARK_REGISTRY.register("name")`.
`runner.py`/`rolling.py` never need to change.

**A new metric**: write the function, then register it with
`register_metric("NAME", fn, shape=...)` in [`metrics.py`](engine/metrics.py) — the
*shape* (declared once, at registration, not guessed by `runner.py`) decides
how it's dispatched:

- `shape="per_horizon"` (the default — RMSFE, MASE, and any new point metric
  with the same job): `fn(errors, *, train_series=None, season=4) -> float`
  (ignore whichever kwargs you don't need). Gets one row per (benchmark,
  horizon) automatically — no `runner.py` edit needed.
- `shape="pooled"` (RMSE is the framework's only one): same function
  signature as `per_horizon`, but computed once across every configured
  horizon (`horizon=0` in the log) instead of once per horizon.
- `shape="paired"` (DM is the framework's only one): a comparison/
  significance test between the model's and a benchmark's errors directly,
  not a value computed on each side independently -
  `fn(errors_a, errors_b, h, ...)` returning an object with `.statistic`/
  `.p_value` attributes (see `DMResult`). Gets the same two-row
  (`{NAME}_statistic`/`{NAME}_pvalue`) treatment DM does, automatically.

`runner.py`'s dispatch loop reads the shape straight from
`METRIC_REGISTRY.get(name).shape` - it doesn't need to change for any of the
three cases above. (An earlier version tracked shape via two hardcoded
frozensets in `runner.py`, disconnected from the registry itself - a metric
registered exactly per the documented pattern could still silently get the
wrong row shape. Fixed by making the registration the one source of truth.)

**A new test method** (in [`runner.py`](engine/runner.py)): a
`(spec, panel, RunConfig, data_range) -> list[dict]` function, registered
`@TEST_METHOD_REGISTRY.register("name")`; use
[`results_log.make_row`](engine/results_log.py) to build each row.

Candidates for later, per the team's Backtesting Field Guide: block
bootstrap confidence intervals, ablation/sensitivity analysis, an automatic
multiple-comparison correction now that the log tracks every model tested,
pinball loss/CRPS if a model ever produces a distribution instead of a point
forecast, directional accuracy.

## 10. File map

| File | Role |
|---|---|
| [`spec.py`](engine/spec.py) | `ModelSpec` — the strict, validated model contract |
| [`config.py`](engine/config.py) | `DataConfig` / `RunConfig` |
| [`data_utils.py`](engine/data_utils.py) | load/trim the input panel, compute `data_range` |
| [`benchmarks.py`](engine/benchmarks.py) | the 4 benchmark models |
| [`metrics.py`](engine/metrics.py) | RMSE/RMSFE, MASE, Diebold-Mariano |
| [`rolling.py`](engine/rolling.py) | rolling-window backtest with embargo |
| [`monte_carlo.py`](engine/monte_carlo.py) | Monte Carlo null-simulation test |
| [`results_log.py`](engine/results_log.py) | CSV schema + append/read/count helpers |
| [`runner.py`](engine/runner.py) | orchestrator (`run_model_tests`) |
| [`registry.py`](engine/registry.py) | generic registry used by the three extension points above |
| [`examples/example_var_model.py`](examples/example_var_model.py) | worked example, runnable standalone |
