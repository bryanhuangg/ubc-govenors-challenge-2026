# Variable EDA

This folder is where candidate series get screened for the model. The `eda`
package is the code; the rest of the folder holds what we run with it and
what we decide to keep.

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

Screening many candidates? Fetch the targets once and reuse them:

```python
targets, skipped = screen.load_targets()          # the five default targets
for var in candidates:
    result = screen.analyze(var, targets=targets)
    screen.save(result, f"reports/eda/{var.slug}")
```

## Screening the whole tracker

`candidates.csv` is the team's variable tracker in machine-readable form: one
row per series with the owner, the tracker's purpose and status, the source
(`valet`, `statcan`, `fred`, `panel` for a series registered in
`helpers/panel.py`, `data` for a `helpers.data` fetcher) and the screener's
`--units` override. Rows marked `unavailable` or `target` are carried through
to the ranking as not screened, with the reason, so the list and the results
never drift apart.

```bash
python -m eda.screen_candidates                      # every row, with figures
python -m eda.screen_candidates --only GSCPI,NHPI    # a few
python -m eda.screen_candidates --no-figures         # about 10 minutes instead of 20
```

A batch writes to a dated folder, `reports/eda/<YYYY-MM-DD>_variable_search/`. Each
candidate gets `<panel_name>/` there and the batch writes `ranking.csv` and
`ranking.md` beside them: verdict, clear and marginal
passes, the chosen transform, and per target the gate result, best
out-of-sample RMSE ratio, peak lead and the sign check against the notes.
Sorted by clear passes, then targets passed, then RMSE ratio. Adding a
candidate means adding a row here and an entry in `variable_notes.toml`.
The 2026-10-03 batch is committed under `reports/eda/2026-10-03_variable_search/`.

## Module map

`screen.py` is the public face and `cli.py` the command line; the work happens in `engine/`. `from eda import screen` is all a
notebook needs. Behind it:

| Module | What it holds |
|---|---|
| `config.py` | every threshold and constant (seasonal strength cut-offs, correlation floors, red-flag limits) |
| `variable.py` | the `Variable` dataclass; loaders from Valet, StatCan and CSV; the shortlist loader |
| `series.py` | frequency inference and alignment; the named transforms |
| `diagnostics.py` | coverage, moments, stationarity, seasonality, persistence, outliers, structural breaks |
| `relationships.py` | lead/lag, Granger, rolling correlation, predictive regression, out-of-sample gain; redundancy and VIF |
| `verdict.py` | transform choice heuristics, the keep/drop recommendation and the sentence saying why |
| `economics.py` | the economic reading: loads `variable_notes.toml` and reads the results against it |
| `analyze.py` | orchestration; `load_targets` for batch runs |
| `figures.py` | the eight diagnostic charts |
| `report.py` | `report.md` and `summary.json` |
| `../cli.py` | `python -m eda` (sits beside `screen.py`, outside engine/) |
| `notebooks/examples/eda_smoke_test.ipynb` | at the repo root: runs every part once, end to end |

## Reading the verdict

KEEP means **not obviously useless**, not "belongs in the model". A variable
earns KEEP by passing any one of three permissive tests (leads the target,
beats an AR benchmark out of sample, Granger-causes it) for any one target.
Whether it belongs in the model is decided by backtesting it against the
shortlist. The report prints this under every verdict, along with a count of
clear against marginal passes; weigh the clear ones. WEAK is the informative
result: failing tests this lenient is strong evidence against a variable.

## Economic notes

`variable_notes.toml` in this folder is the team's economics: for each series
ID, what it measures, the channel it works through, its typical lead, and the
sign theory expects against each target (with the known puzzle when the data
often disagree). The report's "Economic reading" section prints the note and
checks every observed sign against it, flagging contradictions as Q&A risks.
The screener never writes economics of its own: a series with no entry is
reported as having none. Screening something new? Add its entry here, in the
same PR as the report you keep.

## Output

Each run writes `reports/eda/<slug>/` at the repo root with `report.md` (verdict first),
`summary.json` (every number, for ranking candidates against each other) and
`figures/`. That folder is gitignored, so scratch runs cost nothing. To keep a
report the team should see, add it deliberately:

```bash
git add -f reports/eda/<slug>/report.md reports/eda/<slug>/summary.json
```

What belongs in this folder over time:

- `shortlist.csv` or `shortlist.json` — the variables already picked, so new
  candidates can be checked for redundancy with `--shortlist`.
- Run scripts that screen a whole block of candidates in one go and rank them
  by the numbers in `summary.json`.
- Reports we chose to keep.
