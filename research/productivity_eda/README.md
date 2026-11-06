# Productivity and slack EDA (owner Yash)

Exploratory analysis of slack, labour-market tightness, productivity and unit labour costs, built October 1, 2026.
Its `data/processed/eda.json` feeds the slack, productivity and wages graphs in `../domestic_charts/` (through
`prep/build_labour_data.py`), and its raw files feed `../okun_deep_dive/`.

```
python fetch_data.py         # downloads StatCan, Valet and FRED series into data/raw/ (standard library only)
python src/compute.py        # data/raw -> data/processed/eda.json (catalogue, descriptive stats, story charts)
python src/build_page.py     # eda.json -> site/index.html (gitignored)
```

`src/load.py` reads the raw files, `src/compute.py` builds every series and its statistics, `src/notes.py` holds the
reading of each series, and `src/template.html` is the page. The raw data in `data/raw/` is the October 1 pull, so
`compute.py` reproduces the committed `eda.json` exactly (only the `asof` date changes). Rerunning `fetch_data.py`
replaces it with current data. Two Valet catalogue files that nothing reads (`valet_list_series.json`,
`valet_list_groups.json`, 5 MB) are not committed; `fetch_data.py` writes them again.
