# Domestic graphs: housing, growth, labour market, expectations (owner Yash)

The code and data behind Yash's domestic graphs: the analysis and the charts only, not the slides. Graphs use the
team's chart style and helpers from `slides/src/boc_deck`, but nothing here is part of the team deck
(`slides/content/deck.toml` is unchanged).

```
python research/domestic_charts/render_charts.py              # every graph, PNG + PDF -> reports/domestic_charts/
python research/domestic_charts/render_charts.py speed_limit  # just one
```

## Graphs

| Graph | Module | Data | Written by |
|---|---|---|---|
| `shelter_cpi`, `housing_starts` | `charts/housing.py` | `housing_cpi.csv`, `housing_starts.csv` | `prep/build_housing_data.py` (StatCan WDS) |
| `speed_limit`: GDP growth vs the growth that holds unemployment steady | `charts/domestic.py` | `speed_limit.csv` | `prep/build_speed_limit.py` (Okun's law, growth form) |
| `gdp_quarterly`: quarterly growth with the Bank's Q3 and Q4 | `charts/domestic.py` | `gdp_quarterly.csv` | `prep/build_growth_data.py` (StatCan WDS; Bank figures typed in) |
| `job_flows`, `wages_prices`, `unemployment_rate`, `productivity_trend` | `charts/domestic.py` | `lfs_flows.csv`, `wages_prices.csv`, `lfs_headline.csv`, `slack_gap.csv`, `productivity.csv` | `prep/build_labour_data.py` |
| `slack_checks` (appendix) | `charts/domestic.py` | `slack_checks.csv` | `prep/build_slack_checks.py` (from `../okun_deep_dive/results_part5.txt`) |
| `expect_residual`, `expect_pivot` | `charts/expect_model.py` | `expect_residuals.csv`, `expect_pivot_policy.csv` | `prep/build_expect_model_data.py` (from `../expectations_model/out/`) |
| `expect_short`, `expect_long`, `expect_firm_spread`, `expect_breakeven` | `charts/expectations.py` | `expect_surveys.csv`, `expect_bos_dist.csv`, `expect_breakeven.csv` | `prep/build_expectations_data.py` (Valet) |

Run the `prep/` scripts from this folder (`python prep/<name>.py`); each writes into `data/`. The committed CSVs are
the October 31, 2026 build. `build_speed_limit.py`, `build_slack_checks.py` and `build_expect_model_data.py` read only
committed files and reproduce their CSVs exactly. The StatCan and Valet builders fetch live data with `curl`, so a
rerun picks up whatever is newest (on November 5 the housing and GDP files were unchanged and the expectations files
had gained breakevens after October 29).

`build_labour_data.py` takes four downloaded files as arguments, which are not committed: the LFS duration extract
(14-10-0342-01, Canada, 15+, seasonally adjusted, CSV), the LFS WDS JSON for 14-10-0287-01 (vectors 2062809, 2062810,
2062811, 2062815, 2062950), `../productivity_eda/data/processed/eda.json`, and the LFS wages WDS JSON for
14-10-0063-01 (v2132579). Its docstring has the call.

## Growth that holds unemployment steady

Okun's law in growth form with working-age population growth, fitted by OLS on 2003 to 2019 quarterly data:
four-quarter change in unemployment = 0.09 − 0.372 × four-quarter GDP growth + 0.41 × four-quarter growth in the LFS
15+ population. Unemployment is steady when GDP growth = (0.09 + 0.41 × population growth) / 0.372: 4.1% in 2024 Q2,
1.0% in 2026 Q2. Standard errors, the per-capita version and the checks are in `../okun_deep_dive/` (`okun2.py`).
This is not the Bank's potential growth (its "speed limit"): the two agree now but not in 2024, when the population
boom added workers faster than the economy could employ them.
