# UBC Governor's Challenge 2026

Bank of Canada Governor's Challenge — UBC team repository.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Layout

```
src/govchallenge/   Python package (models, data loading, forecasting)
data/raw/           Raw downloaded data (not committed)
data/processed/     Cleaned data (not committed)
notebooks/          Exploratory analysis
references/         Papers and reading material
tests/              Tests
```
