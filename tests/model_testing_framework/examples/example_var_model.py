"""Worked example: wiring a statsmodels VAR into a ModelSpec and running it
through the framework end to end.

Not part of the framework itself - a template to copy when defining a real
candidate model. Uses a small synthetic panel so this runs standalone without
needing real StatCan/Valet data; swap `panel` in `main()` for a real quarterly
DataFrame (see MANUAL.md's "Preparing the input panel" section) to test an
actual candidate.

Run with (repo venv active, `pip install -e ".[dev]"` already done):

    python -m model_testing_framework.examples.example_var_model

from the repo root or any other directory: the editable install registers
`model_testing_framework` as a package (tests/ is the backtesting source root).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.api import VAR

from model_testing_framework import DataConfig, ModelSpec, ModelType, RunConfig, run_model_tests


def _make_synthetic_panel(n_quarters: int = 60, seed: int = 0) -> pd.DataFrame:
    """A small synthetic quarterly panel standing in for a real Total-CPI +
    policy-rate panel, so this example is runnable without real data.
    """
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2010-01-01", periods=n_quarters, freq="QS")
    cpi = 100 + np.cumsum(rng.normal(0.3, 0.5, size=n_quarters))
    policy_rate = 2 + np.cumsum(rng.normal(0.0, 0.15, size=n_quarters))
    return pd.DataFrame({"CPI_TOTAL": cpi, "POLICY_RATE": policy_rate}, index=dates)


class _FittedVAR:
    """Adapts a statsmodels VARResults to the framework's FittedModel
    protocol: just `.forecast(horizon) -> np.ndarray` for the target column.
    """

    def __init__(self, results, target_col: int):
        self.results = results
        self.target_col = target_col

    def forecast(self, horizon: int) -> np.ndarray:
        last_obs = self.results.endog[-self.results.k_ar :]
        path = self.results.forecast(last_obs, steps=horizon)
        return np.asarray(path[:, self.target_col], dtype=float)


def fit_var_2(train: pd.DataFrame) -> _FittedVAR:
    """The `fit` callable a ModelSpec wraps - here, a plain statsmodels VAR(2)
    over every column in `train` (column order matches spec.variables, so
    target_col=0 is always spec.variables[0]).
    """
    results = VAR(train.to_numpy()).fit(2)
    return _FittedVAR(results, target_col=0)


def build_spec() -> ModelSpec:
    return ModelSpec(
        model_id="example_var2_cpi_policyrate",
        model_type=ModelType.VAR,
        variables=("CPI_TOTAL", "POLICY_RATE"),
        lags=2,
        fit=fit_var_2,
        notes="Toy 2-variable VAR(2) example wiring - see MANUAL.md.",
    )


def main() -> None:
    panel = _make_synthetic_panel()
    spec = build_spec()
    # DataConfig only needs the panel - which variables/exogenous to pull from
    # it comes from `spec` itself (spec.all_series), so there's no separate
    # copy of the variable list that could drift out of sync with the spec.
    data_config = DataConfig(panel=panel)
    # Fewer Monte Carlo draws than the 200-draw default, so the example runs quickly.
    run_config = RunConfig(mc_draws=50)

    new_rows = run_model_tests(spec, data_config, run_config)
    print(new_rows.to_string(index=False))


if __name__ == "__main__":
    main()
