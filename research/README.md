# Research

Standalone analysis that is not a model, an evaluation package or a dated notebook run: scripts with their inputs
and printed results, kept so every number and graph they produced can be rebuilt. Each folder has its own README
with the run order.

| Folder | What it is |
|---|---|
| [`okun_deep_dive/`](okun_deep_dive/) | Okun's law robustness tests and the growth form behind "the growth that holds unemployment steady" |
| [`expectations_model/`](expectations_model/) | Beaudry, Carter and Lahiri (2026) level-k pivot model solved for Canada, and its residual test on US and Canadian expectations |
| [`productivity_eda/`](productivity_eda/) | Productivity, slack and labour-cost EDA; source data for the two folders above and below |
| [`domestic_charts/`](domestic_charts/) | Data builders and chart code for the domestic graphs (housing, growth, labour market, expectations, slack checks) |

Python 3.11+ with pandas, numpy, scipy, statsmodels and matplotlib (all installed by `pip install -e ".[dev]"`). Generated graphs go to `reports/domestic_charts/`, which is gitignored.
