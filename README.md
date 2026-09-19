# UBC Governor's Challenge 2026

Bank of Canada Governor's Challenge — UBC team repository.

## Setup

```bash
python -m venv .venv          # Windows: py -3.12 -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Layout

```
src/govchallenge/   Modelling code: data loading, targets, variable EDA, forecasting models
tests/              Backtesting: model_testing_framework/ evaluates candidate models
                    against benchmarks and the MPR (see its MANUAL.md)
dev/                Developer checks: pytest unit tests for the package (run `pytest`)
data/raw/           Raw downloaded data
data/processed/     Cleaned data
notebooks/          Exploratory analysis
references/         Papers and reading material
```

`tests/` means model evaluation, not unit tests. Anything that scores a
forecasting model against benchmarks lives there and is installed as the
`model_testing_framework` package. Unit tests for library code go in `dev/`
and are optional; `pytest` is configured to look there.

## Variable EDA

`govchallenge.eda` works out whether a candidate series earns a slot in the
model, and in what form. Point it at a variable and it reports data quality and
publication lag, picks a transform, establishes the order of integration,
checks seasonality and persistence, flags outliers and structural breaks,
measures lead/lag and out-of-sample predictive power against the policy
targets, and checks redundancy against variables already shortlisted.

```bash
python -m govchallenge.eda valet FXUSDCAD --start 2000-01-01
python -m govchallenge.eda statcan v65201210 --targets cpi,rate
python -m govchallenge.eda csv data/raw/x.csv --column starts --date-col REF_DATE
python -m govchallenge.eda --list-targets
```

Each run writes `reports/eda/<slug>/` containing `report.md` (verdict first),
`summary.json` (every number, for ranking variables against each other) and
`figures/`. That directory is gitignored — commit a report only when you mean to.

### Targets

Candidates are scored against the things the Challenge asks us to project:
total CPI and CPI-trim inflation, monthly and quarterly real GDP growth, the
unemployment rate, and the overnight rate target. All are pulled live from
Valet and the StatCan WDS and need no credentials.

US targets (`us_cpi`, `fed_funds`, `wti`) come from FRED and need a free key in
`FRED_API_KEY`; without it they are skipped with a note in the report rather
than failing the run.

```bash
export FRED_API_KEY=your_key_here   # https://fredaccount.stlouisfed.org/apikeys
```

### Reading the output

- **Peak lead** — positive means the variable moves *before* the target, which
  is what makes it a forecasting input rather than a description.
- **OOS RMSE ratio** — below 1 means it beat an AR benchmark on data the
  regression had not seen. In-sample R² rewards overfitting; this does not.
- **Redundancy** — pass `--shortlist` (a wide CSV, or a JSON list of specs such
  as `[{"name": "CORRA", "valet": "AVG.INTWO"}]`) to check the candidate against
  what the team has already picked.
- **Series read as** — whether the variable was taken to be already in percent
  (so it gets differenced into percentage points) or a level (so it gets a
  growth rate). Source metadata is unreliable here: Valet describes CPI-trim,
  which is published as a y/y rate, purely in terms of its price index, and
  StatCan stamps "at annual rates" onto dollar levels. The inference is made
  from the values and printed on every run — if it is ever wrong, override it
  with `--units percent` or `--units level`.

### Python API

```python
from govchallenge import eda

var = eda.from_valet("CPI_TRIM", start="2000-01-01")
result = eda.analyze(var, target_keys=["gdp_m", "unemp"])
print(result["verdict"]["recommendation"])
eda.save(result, "reports/eda/cpi-trim")
```
