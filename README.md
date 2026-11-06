# UBC Governor's Challenge 2026

UBC team code for the Bank of Canada Governor's Challenge 2026. We forecast
Canadian economic metrics and present a policy recommendation against the Bank's own Monetary Policy Report.

This file is for using the repo. [`AGENTS.md`](AGENTS.md) is for changing it.

## Setup

Python 3.11 or later. On Windows `python` may be the Microsoft Store stub, so
use `py -3.12`.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

The estimators run in R. Install R 4.5 or later and, in R,
`install.packages(c("bsvars", "BVAR", "vars"))`. Rscript is found from the
`RSCRIPT` environment variable, the PATH, or `C:/Program Files/R/R-*/bin`.
On Windows, run it from PowerShell or a Python subprocess rather than Git Bash.

Data comes live from the Bank of Canada's Valet API and Statistics Canada,
with no credentials. The US series in the screener's target list come from
FRED and need a free key in `FRED_API_KEY`, set in the environment or in a
`.env` file at the repo root (gitignored); without it they are skipped with a
note, not an error.

## Layout

```
src/helpers/          data fetchers (Valet, StatCan, FRED), policy targets, panel.py (series registry -> quarterly panel)
                      okun.py (Okun's law slack checks against the Bank's output gap)
                      tariffs.py (tariff-scenario inputs), scenarios.py (conditional forecasts and their checks), triggers.py (trigger events in history and in posterior draws)
src/models/           estimators, each a Python bridge + R script: bsvars (SBVAR), bvar (BVAR), svar (vars)
tests/                everything we run to evaluate things. Not unit tests.
  backtesting/        candidates vs benchmarks; see tests/backtesting/README.md
  eda/                variable screening: does a series earn a slot in the model; see tests/eda/README.md
notebooks/            worked runs, one dated file per run, committed with outputs
  examples/           smoke-test notebooks, one per evaluation package
data/raw/             downloaded inputs, created on demand
references/           papers and the data-source inventory (references/data_sources.md)
research/             standalone analysis scripts with their inputs and results (Okun deep dive, expectations model,
                      productivity EDA, domestic graphs); see research/README.md
reports/              generated output, gitignored except its README
slides/               presentation: graph and slide style, deck builder, style guide; see slides/README.md
```

## Where to start

- **Does it work?** Run the two notebooks in `notebooks/examples/` top to
  bottom. They need internet.
- **Screening a variable.** `python -m eda --list-targets`, then
  [`tests/eda/README.md`](tests/eda/README.md).
- **Backtesting a model.** `python -m backtesting.examples.example_var_model`,
  then [`tests/backtesting/README.md`](tests/backtesting/README.md).
- **What has been run.** `notebooks/` holds the six-variable SBVAR, the
  SBVAR/BVAR/SVAR model ablation and the variable swaps, then the final SBVAR
  (`2026-10-06_sbvar_cpi_total.ipynb`) and the work built on it, most recently
  three respecifications with the US policy rate (`2026-10-24_sbvar_respecified.ipynb`).
  [`notebooks/2026-09-26_assumptions.md`](notebooks/2026-09-26_assumptions.md)
  lists every assumption behind that batch and which ones were shown to matter.
- **Where the output went.** [`reports/README.md`](reports/README.md).
  Nothing under `reports/` is committed unless added with `git add -f`.
