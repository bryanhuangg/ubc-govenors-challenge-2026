# Working in this repo

UBC team code for the Bank of Canada Governor's Challenge 2026. We forecast
Canadian CPI, CPI-trim, GDP growth, unemployment and the policy rate, and
present a policy recommendation against the Bank's own Monetary Policy Report.
This file is for anyone, human or agent, changing the code. `README.md` is
for using it.

## Layout and what the names mean

```
src/helpers/          shared library: data fetchers (Valet, StatCan, FRED), policy targets,
                      panel.py (series registry -> quarterly panel the backtester takes)
src/models/           estimators, each a Python bridge + R script: bsvars (SBVAR), bvar (BVAR), svar (vars)
tests/                everything we RUN to evaluate things. Not unit tests.
  backtesting/        model testing framework: candidates vs benchmarks; ideas/ holds one module per candidate idea
  eda/                variable screening: does a series earn a slot in the model
reports/              generated output, gitignored except its README (reports/eda/<slug>/ from the screener,
                      reports/eda/<date>_variable_search/ from a batch)
notebooks/            worked runs, one dated file per run, committed WITH outputs so results are readable on GitHub
                      (<date>_sbvar, <date>_model_ablation, ...; date first so they sort); <date>_assumptions.md lists the assumptions behind a batch
  examples/           two smoke-test notebooks, one per package, committed without outputs
data/raw/             downloaded inputs (StatCan cache); created on demand and NOT gitignored, so commit only what you mean to
data/processed/       reserved for cleaned data; holds only a .gitkeep today and nothing reads from it
references/           papers and the data-source inventory
```

Rules that came out of deliberate decisions, so do not undo them casually:

- **`tests/` means evaluation, not software tests.** There are no pytest unit
  tests and we are not adding any. Correctness is checked with golden runs
  (below) and the smoke-test notebooks.
- **Models live in `src/models/`, evaluation in `tests/`.** An estimator
  exposes `make_fit(...)` for a `ModelSpec` and never imports `backtesting`;
  the backtester never imports a specific model.
- **Each evaluation package keeps its code in `engine/`** and only workspace
  files at the top level. Public faces stay outside `engine/`: `tests/eda/screen.py`
  and `cli.py`; for backtesting the package `__init__.py` is the facade.
  Import from the package, never from `engine` directly.
- **Every folder guide is `README.md`.** No `MANUAL.md`, `GUIDE.md`, or similar.
- **The top-level `README.md` stays short.** Setup, the layout, and links to
  the folder READMEs. How to use a package is documented once, in that
  package's README, never repeated at the top level.
- **Each notebook writes its own log** under `reports/<topic>/results_log.csv`
  (`sbvar/`, `ablation/`, `alternatives/` so far) and `reports/README.md`
  lists them. A batch of notebooks gets one `<date>_assumptions.md` beside
  them recording every modelling choice and which ones were shown to matter.
- **Generated output never lives inside a package.** It goes under `reports/`.
- **Notebooks do not prescribe an environment.** Teammates use different
  editors and kernels. At most, one line saying to `pip install -e ".[dev]"`.
- **Backtest rows go to `reports/backtesting/results_log.csv`, gitignored.**
  Nothing under `reports/` is committed, so runs never dirty the tree. The
  plan is one file per deliberate run there, plus a helper that reads them
  back into one table; until then the log is a scratch record, not the team's.
- **`.gitkeep` only where a folder would otherwise be empty.** Remove it the
  moment the folder gets a real file.

## Packaging

`pyproject.toml` lists packages explicitly with a `package-dir` mapping:
`helpers` and `models` from `src/`, `backtesting` from `tests/backtesting`,
`eda` from `tests/eda`, plus their `engine` and `examples` subpackages.
`models` ships its `.R` file as package data. After
`pip install -e ".[dev]"` all three import from any directory. **Adding a
subpackage means adding it to that list.** Reinstall after any folder move.

## Things that silently break when files move

Python imports survive moves because the code uses relative imports. These do not:

1. **Computed repo paths.** `helpers/data.py` (`RAW`), `eda/engine/config.py`
   (`REPO`), `eda/engine/economics.py` (`NOTES_PATH`),
   `backtesting/engine/benchmarks.py` (`DEFAULT_MPR_PATH`) and
   `backtesting/engine/results_log.py` (`DEFAULT_LOG_PATH`) count `parents[N]`
   from their own file. Moving a file one level changes N. Check all five after
   any move; the smoke-test notebooks print them. `NOTES_PATH` fails quietly
   if wrong: every report just says no note is on file.
2. **Absolute imports and `python -m` paths** in examples, notebooks and READMEs.
3. **Relative links in READMEs.**
4. **The setuptools package list** described above.

## How to verify a change

There is no test suite. Use these, in increasing cost:

- `python -m eda --list-targets` and `python -m backtesting.examples.example_var_model`
  from the repo root and from an unrelated directory. Both must run.
- Execute both notebooks headlessly:
  `jupyter nbconvert --to notebook --execute notebooks/examples/<name>.ipynb --output /tmp/x.ipynb`.
  Every cell must pass. They need internet.
- **Golden run for the screener.** Before touching anything under `tests/eda/engine/`,
  screen a handful of fixed inputs (cached CSVs, targets patched to load from
  cache so nothing hits the network) and save `report.md`, `summary.json` and
  the figures. Repeat after the change and diff. Anything other than the
  `generated_at` timestamp changing means behaviour changed. The screener is
  deterministic, so this is an exact check.
- **Rolling-backtest rows are deterministic; Monte Carlo rows are not**
  (the null-simulation RNG is unseeded). When comparing backtester output
  before and after a change, drop `test_method == "monte_carlo"` rows.

After any run, `git status` must be clean. Delete anything under `reports/`
that you do not mean to keep.

## Data-source gotchas

See `references/data_sources.md` for the inventory. The ones that bite:

- Valet's `CPI_TRIM`, `CPI_MEDIAN` and `STATIC_TOTALCPICHANGE` are already y/y
  percentage changes, not indices. Difference them; never take growth rates.
  The screener infers this from the values and prints "Series read as"; the
  `--units` flag overrides it.
- Valet `STATIC_TOTALCPICHANGE` and `CPI_TRIM` start in 1995, `FXUSDCAD` in
  2017 and `V39079` (overnight target) in 2009. `helpers/panel.py` splices
  longer histories for the policy rate (StatCan Bank rate minus 25 bp) and
  USD/CAD (StatCan `v37426` then Valet `FXMUSDCAD`); see its docstring before
  changing either.
- `INDINF_OUTGAPMPR_Q` is the Bank's *current* output-gap estimate for every
  past quarter, not what it believed at the time. Backtests on it are
  optimistic, like everything else here that uses revised data. The gap
  series (all three vintages) also update only with each MPR, so any panel
  that includes one ends at the last MPR quarter; `GDP_MONTHLY` and
  `GDP_GROWTH` are the activity measures that reach the latest quarter.
- StatCan stamps "at annual rates" onto dollar levels. Do not trust source
  text about units; trust the numbers.
- FRED targets and candidates need `FRED_API_KEY`, read from the environment
  or from a gitignored `.env` at the repo root; without it they are skipped
  with a note, not an error. FRED's keyless CSV endpoint times out from some
  networks; the API with a key works.
- GSCPI (NY Fed) and Brent (EIA) have no API. `helpers/data.py` downloads
  their Excel files once (needs `xlrd`, in the dev extras) and caches
  `data/raw/gscpi.csv` and `data/raw/brent_monthly.csv`, which are committed.
- `data/raw/boc_mpr_forecasts.csv` does not exist yet, so the MPR benchmark
  logs `DATA_UNAVAILABLE`. That is expected, not a bug.

## R

The estimators run in R: `bsvars` (SBVAR), `BVAR` (reduced-form BVAR) and
`vars` (OLS VAR/SVAR), each as a Python module plus an `*_fit.R` script in
`src/models/`, with the subprocess plumbing shared in `models/_r.py`. You
need R and `install.packages(c("bsvars", "BVAR", "vars"))`; Rscript is found
from `RSCRIPT`, the PATH, or `C:/Program Files/R/R-*/bin`. Keep each R
script to one job: estimate, forecast, write `forecast.csv` (and `irf.csv`);
everything else stays in Python so the backtester and notebooks do not change. On this Windows setup running
Rscript from Git Bash segfaults on load; from PowerShell or a Python
subprocess it is fine.

## Windows notes

Most of the team is on Windows. `python` may resolve to the Microsoft Store
stub; use `py -3.12`. Console encoding is cp1252: write files with
`encoding="utf-8"` explicitly, and expect box-drawing or Greek characters in
console output to need `errors="replace"`. Git converts line endings; the
`LF will be replaced by CRLF` warnings are noise.

## Git and review

- Work on a branch and open a PR. **The team lead merges; agents never merge.**
- Do not push to a teammate's branch. Branch from it and open a PR instead.
- Commit messages say what changed and why in plain prose. No attribution
  trailers.
- When a PR moves folders, its description lists the computed paths and
  imports that were checked, and the checks that were run.

## What is next

Done so far: the panel builder (`helpers/panel.py`); the three R bridges
(`models/bsvars.py`, `models/bvar.py`, `models/svar.py`) sharing
`models/_r.py`; and three notebooks with their assumptions file: the
six-variable SBVAR with its lag ablation, the SBVAR/BVAR/SVAR model ablation
at 1, 2, 4 and 8 lags, and the one-at-a-time variable swaps (PR #9). The
reading so far is that BVAR(4) forecasts best and bsvars is kept for the
structural story. The team's variable tracker is now `tests/eda/candidates.csv`,
screened in one go by `python -m eda.screen_candidates`; the 2026-10-03 ranking
and reports are committed under `reports/eda/2026-10-03_variable_search/`.
`notebooks/2026-10-03_model_search.ipynb` is the model search in one place,
written to be read start to finish: how a model is scored, the screen as
documentation, then every testable tracker series added to the September six
as a seventh variable (BVAR(4), both inflation targets, two sample groups),
pairs from whatever advanced, the pick, the drop-one check, and the chosen
seven variables under the bsvars prior against the Minnesota prior. Its rules
are in `2026-10-03_assumptions.md`; the engine is
`tests/backtesting/ideas/variable_search.py` with `model_search.py` as the
configuration, on `backtesting.quick_run`. The reading: the seven-variable
model (BCPI, output gap, unemployment, the inflation series, Consensus
expectations, policy rate, USD/CAD), fit on total CPI for the projection and on
CPI-trim for the policy story; expectations help trim and are neutral for
headline; no other tracker series clears both fold sets; every baseline slot
earns its place; the structural model is the same model with a recursive
ordering, and the bsvars package's prior forecasts far worse on these windows,
so forecasts come from the Minnesota-prior fit. `models.bsvars` also takes an
exogenous block (held at last value, or a scenario path) for the oil scenarios.

In rough order: `data/raw/boc_mpr_forecasts.csv` (Valet carries the MPR
projection tables as `MPR_<yyyy>M<mm>_SQP_CAN_CPI_YOY` and friends, so it can
be built from the API), a seed for the Monte Carlo draws, and moving
backtest results to one file per deliberate run under `reports/`.
