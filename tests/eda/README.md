# Variable EDA

This folder is where candidate series get screened for the model. `screen.py`
is the code; the rest of the folder holds what we run with it and what we
decide to keep.

```bash
python -m eda valet FXUSDCAD --start 2000-01-01
python -m eda statcan v65201210 --targets cpi,rate
python -m eda --list-targets
```

```python
from eda import screen

var = screen.from_valet("CPI_TRIM", start="2000-01-01")
result = screen.analyze(var, target_keys=["gdp_m", "unemp"])
print(result["verdict"]["recommendation"])
```

Each run writes `reports/<slug>/` here with `report.md` (verdict first),
`summary.json` (every number, for ranking candidates against each other) and
`figures/`. That folder is gitignored, so scratch runs cost nothing. To keep a
report the team should see, add it deliberately:

```bash
git add -f tests/eda/reports/<slug>/report.md tests/eda/reports/<slug>/summary.json
```

What belongs in this folder over time:

- `shortlist.csv` or `shortlist.json` — the variables already picked, so new
  candidates can be checked for redundancy with `--shortlist`.
- Run scripts that screen a whole block of candidates in one go and rank them
  by the numbers in `summary.json`.
- Reports we chose to keep.
