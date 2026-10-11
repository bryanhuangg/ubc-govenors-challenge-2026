"""Tariff inputs for the scenario notebooks.

Two measures of the US effective tariff rate (ETR) on Canadian goods, trade policy
uncertainty (TPU), the scenario paths built from them, and the Bank of Canada's July 2025
escalation scenario, which calibrates the level channel.

    from helpers import tariffs
    measures = tariffs.etr_measures(df.index)          # Bank of Canada and realised, now / low / high
    tariffs.scenario_path(m.now, m.low, m.high, "escalation, 24 months", horizon=10, start=1)
    tariffs.boc_escalation_deviation()                 # the Bank's escalation minus its current-tariff path

The data are committed under ``data/raw/`` and refreshed by hand (see
``references/data_sources.md``):

- ``tpu_monthly.csv``: Caldara, Iacoviello, Molligo, Prestipino and Raffo TPU, monthly from 1960.
- ``etr_realised_quarterly.csv``: US calculated duties on imports from Canada over those
  imports, 2015Q1 onward (the tariff workstream's calculation from Census files).
- ``boc_etr_vintages.csv``: the Bank's US ETR on Canadian goods, one value per MPR.

The two ETR measures are different objects. The Bank's applies statutory rates to fixed 2024
export weights (5.0% in the July 2026 MPR); the realised series is what was actually collected
after CUSMA claims, US-content deductions and exemptions (3.03% in 2026Q2).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import RAW

SCENARIOS = ("de-escalation", "current regime", "escalation, 24 months", "escalation, temporary")

# Bank of Canada July 2025 MPR scenarios, 2025Q2-2027Q4, as transcribed in the tariff
# workstream's deck (its source S31). CPI is y/y %, GDP an index of the level.
BOC_JULY_2025 = {
    "quarters": pd.period_range("2025Q2", "2027Q4", freq="Q"),
    "cpi": {"current": [1.7, 1.8, 1.9, 1.7, 2.0, 2.1, 2.1, 2.0, 1.9, 1.9, 1.9],
            "escalation": [1.7, 1.8, 2.1, 2.0, 2.4, 2.6, 2.3, 2.1, 2.0, 1.8, 1.8]},
    "gdp": {"current": [99.4, 99.8, 100.1, 100.45, 100.75, 101.1, 101.4, 101.8, 102.4, 103.0, 103.7],
            "escalation": [99.4, 99.0, 99.0, 99.0, 99.1, 99.4, 99.8, 100.3, 101.0, 101.7, 102.2]},
}


# --- data --------------------------------------------------------------------------------------

def tpu_quarterly() -> pd.Series:
    """TPU index, quarterly mean of complete quarters, in index points."""
    monthly = pd.read_csv(RAW / "tpu_monthly.csv", parse_dates=["date"], index_col="date")["tpu"]
    complete = monthly.resample("QS").count() == 3
    return monthly.resample("QS").mean()[complete].rename("TPU")


def _realised_table() -> pd.DataFrame:
    t = pd.read_csv(RAW / "etr_realised_quarterly.csv")
    t.index = pd.PeriodIndex(t["quarter"], freq="Q").to_timestamp()
    return t


def realised_pre_trade_war() -> float:
    """Realised ETR before the trade war: the 2015-17 import-weighted mean, about 0.071%."""
    pre = _realised_table().loc["2015":"2017"]
    return 100 * pre["duties_usd_bn"].sum() / pre["imports_usd_bn"].sum()


def etr_realised(index: pd.DatetimeIndex) -> pd.Series:
    """Realised ETR on ``index``. Before 2015 it is the 2015-17 mean: tariffs were close to zero
    under the FTA/NAFTA, and Census calculated duties exclude the softwood-lumber AD/CVD deposits."""
    t = _realised_table()
    s = t["etr_pct"].reindex(index)
    s[index < t.index.min()] = realised_pre_trade_war()
    return s.rename("ETR_REAL")


def etr_boc(index: pd.DatetimeIndex) -> pd.Series:
    """The Bank's ETR on ``index``: 0.1% before 2025, 1.5% in 2025Q1 (the March 2025 tariffs were
    in force for about a month of it, an assumption), then each MPR's value in the quarter before
    its publication."""
    s = pd.Series(0.1, index=index, name="ETR_BOC")
    s[s.index == pd.Timestamp("2025-01-01")] = 1.5
    vintages = pd.read_csv(RAW / "boc_etr_vintages.csv")
    for q, v in zip(vintages["assigned_quarter"], vintages["us_etr_on_canada_pct"]):
        t = pd.Period(q, freq="Q").to_timestamp()
        if t.year >= 2025 and t in s.index:
            s[t] = v
    return s


# --- scenario levels -----------------------------------------------------------------------------

@dataclass(frozen=True)
class EtrMeasure:
    key: str        # "boc" or "realised"
    label: str
    column: str     # panel column name
    now: float      # current regime, latest quarter
    low: float      # de-escalation: pre-trade-war level
    high: float     # escalation: broad statutory tariff mapped to this measure


def etr_measures(index: pd.DatetimeIndex, uncovered: float = 0.80, broad: float = 10.0) -> dict[str, EtrMeasure]:
    """Scenario levels on both measures.

    A broad ``broad``% statutory tariff is not ETR = ``broad``. It lands on goods not already
    tariffed, a share ``uncovered`` of Canada-to-US exports, so the Bank's ETR rises by
    ``broad * uncovered``. The realised ETR rises by the same amount times today's
    realised-to-statutory ratio, the share of the statutory wedge actually collected.
    """
    boc_now = float(etr_boc(index).iloc[-1])
    real_now = float(etr_realised(index).iloc[-1])
    step = broad * uncovered
    return {
        "boc": EtrMeasure("boc", "Bank of Canada measure", "ETR_BOC", boc_now, 0.1, boc_now + step),
        "realised": EtrMeasure("realised", "realised series", "ETR_REAL", real_now,
                               float(round(realised_pre_trade_war(), 3)), real_now + step * real_now / boc_now),
    }


def scenario_path(now: float, low: float, high: float, scenario: str, horizon: int, start: int,
                  *, glide: int = 0, hold: int = 4, unwind: int = 4) -> np.ndarray:
    """One scenario as a path of ``horizon`` quarters; quarters before ``start`` stay at ``now``.

    de-escalation           to ``low``, at once (``glide`` = 0) or linearly over ``glide`` quarters
    current regime          ``now`` throughout
    escalation, 24 months   ``high`` from ``start`` to the end of the horizon
    escalation, temporary   ``high`` for ``hold`` quarters, then back to ``now`` linearly over ``unwind``
    """
    p = np.full(horizon, float(now))
    if scenario == "de-escalation":
        for i in range(horizon - start):
            frac = 1.0 if glide == 0 else min(1.0, (i + 1) / glide)
            p[start + i] = now + (low - now) * frac
    elif scenario == "escalation, 24 months":
        p[start:] = high
    elif scenario == "escalation, temporary":
        p[start:start + hold] = high
        for i in range(unwind):
            if start + hold + i < horizon:
                p[start + hold + i] = high + (now - high) * (i + 1) / unwind
    elif scenario != "current regime":
        raise ValueError(f"unknown scenario {scenario!r}; expected one of {SCENARIOS}")
    return p


def tpu_path(now: float, low: float, high: float, scenario: str, horizon: int, start: int) -> np.ndarray:
    """TPU scenario in index points. Built in logs, so the glide and unwind are proportional;
    de-escalation glides to ``low`` over four quarters, since uncertainty does not vanish overnight."""
    return np.exp(scenario_path(np.log(now), np.log(low), np.log(high), scenario, horizon, start, glide=4))


# --- Bank of Canada calibration ------------------------------------------------------------------

def boc_escalation_deviation() -> pd.DataFrame:
    """The Bank's July 2025 escalation minus its current-tariff scenario, by quarter after the shock
    (the first row is the first shocked quarter, 2025Q3): CPI in pp, GDP level in %, and GDP as q/q
    annualised growth in pp, the form the model takes."""
    cpi = np.subtract(BOC_JULY_2025["cpi"]["escalation"], BOC_JULY_2025["cpi"]["current"])
    level = 100 * (np.divide(BOC_JULY_2025["gdp"]["escalation"], BOC_JULY_2025["gdp"]["current"]) - 1)
    growth = 400 * np.diff(np.log(1 + level / 100))
    out = pd.DataFrame({"cpi_pp": cpi[1:], "gdp_level_pct": level[1:], "gdp_growth_saar_pp": growth})
    out.index = pd.RangeIndex(1, len(out) + 1, name="quarters after shock")
    return out


def place(dev: np.ndarray, horizon: int, start: int, scale: float = 1.0) -> np.ndarray:
    """Put a deviation that begins in its first element at forecast quarter ``start``, scaled;
    zero before ``start`` and truncated at ``horizon``."""
    out = np.zeros(horizon)
    n = min(len(dev), horizon - start)
    out[start:start + n] = scale * np.asarray(dev)[:n]
    return out
