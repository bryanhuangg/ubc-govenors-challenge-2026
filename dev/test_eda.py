"""Tests for the variable EDA engine.

Every series here is synthetic with a known construction, so each test asserts
that a diagnostic recovers something we put in on purpose. No network access.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from govchallenge import eda


# ---------------------------------------------------------------------------
# Fixtures: series with properties we know because we built them
# ---------------------------------------------------------------------------


def monthly_index(n: int, start: str = "1995-01-01") -> pd.DatetimeIndex:
    return pd.date_range(start, periods=n, freq="MS")


@pytest.fixture
def random_walk() -> pd.Series:
    """I(1) by construction."""
    rng = np.random.default_rng(0)
    n = 300
    return pd.Series(100 + np.cumsum(rng.normal(0.1, 1.0, n)), index=monthly_index(n))


@pytest.fixture
def white_noise() -> pd.Series:
    """I(0) by construction."""
    rng = np.random.default_rng(1)
    n = 300
    return pd.Series(rng.normal(5.0, 1.0, n), index=monthly_index(n))


@pytest.fixture
def seasonal() -> pd.Series:
    """A large, clean twelve-month cycle on a small trend."""
    n = 300
    t = np.arange(n)
    rng = np.random.default_rng(2)
    values = 100 + 0.05 * t + 8 * np.sin(2 * np.pi * t / 12) + rng.normal(0, 0.4, n)
    return pd.Series(values, index=monthly_index(n))


@pytest.fixture
def leading_pair() -> tuple[pd.Series, pd.Series]:
    """A variable that leads its target by exactly 5 periods."""
    rng = np.random.default_rng(3)
    n = 360
    idx = monthly_index(n)
    lead = pd.Series(rng.normal(0, 1, n), index=idx).rolling(6).mean().dropna()
    target = (lead.shift(5) * 0.9 + pd.Series(rng.normal(0, 0.3, len(lead)), index=lead.index)).dropna()
    return lead, target


# ---------------------------------------------------------------------------
# Frequency
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "freq,expected_code,expected_ppy",
    [("D", "D", 252), ("MS", "M", 12), ("QS", "Q", 4), ("YS", "A", 1)],
)
def test_infer_frequency(freq, expected_code, expected_ppy):
    idx = pd.date_range("2000-01-01", periods=60, freq=freq)
    got = eda.infer_frequency(idx)
    assert got["code"] == expected_code
    assert got["periods_per_year"] == expected_ppy


def test_align_frequency_never_upsamples(random_walk):
    quarterly = random_walk.resample("QS").mean()
    a, b, freq = eda.align_frequency(random_walk, quarterly)
    assert freq["code"] == "Q"
    assert len(a) == pytest.approx(len(quarterly), abs=2)


# ---------------------------------------------------------------------------
# Transforms
# ---------------------------------------------------------------------------


def test_yoy_recovers_known_growth():
    n = 60
    s = pd.Series(100 * 1.02 ** (np.arange(n) / 12), index=monthly_index(n))
    yoy = eda.transform(s, "yoy", 12).dropna()
    assert yoy.mean() == pytest.approx(2.0, abs=0.05)


def test_saar_annualises_a_constant_monthly_rate():
    n = 40
    s = pd.Series(100 * 1.01 ** np.arange(n), index=monthly_index(n))
    saar = eda.transform(s, "saar", 12).dropna()
    expected = (1.01 ** 12 - 1) * 100
    assert saar.mean() == pytest.approx(expected, rel=1e-6)


def test_transform_panel_skips_log_of_negative_values():
    n = 60
    s = pd.Series(np.linspace(-5, 5, n), index=monthly_index(n))
    panel = eda.transform_panel(s, 12)
    assert "log" not in panel
    assert "diff" in panel


# ---------------------------------------------------------------------------
# Stationarity
# ---------------------------------------------------------------------------


def test_white_noise_is_i0(white_noise):
    panel = eda.transform_panel(white_noise, 12)
    assert eda.integration_order(panel)["order"] == "I(0)"


def test_random_walk_is_i1(random_walk):
    panel = eda.transform_panel(random_walk, 12)
    assert eda.integration_order(panel)["order"] == "I(1)"


# ---------------------------------------------------------------------------
# Seasonality
# ---------------------------------------------------------------------------


def test_seasonality_detected(seasonal):
    r = eda.seasonality(seasonal, 12)
    assert r["applicable"]
    assert r["seasonal_strength"] > 0.8
    assert "strong seasonality" in r["verdict"]


def test_no_false_seasonality(white_noise):
    r = eda.seasonality(white_noise, 12)
    assert r["seasonal_strength"] < 0.5


def test_seasonality_not_applicable_when_annual():
    n = 30
    s = pd.Series(np.arange(n, dtype=float), index=pd.date_range("1990-01-01", periods=n, freq="YS"))
    assert eda.seasonality(s, 1)["applicable"] is False


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------


def test_ar1_coefficient_recovered():
    rng = np.random.default_rng(4)
    n, phi = 600, 0.7
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + rng.normal(0, 1)
    s = pd.Series(x, index=monthly_index(n))
    assert eda.persistence(s, 12)["ar1"] == pytest.approx(phi, abs=0.1)


def test_half_life_matches_theory():
    rng = np.random.default_rng(5)
    n, phi = 800, 0.5
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + rng.normal(0, 1)
    s = pd.Series(x, index=monthly_index(n))
    assert eda.persistence(s, 12)["shock_half_life_periods"] == pytest.approx(1.0, abs=0.3)


# ---------------------------------------------------------------------------
# Outliers and breaks
# ---------------------------------------------------------------------------


def test_outlier_is_flagged(white_noise):
    s = white_noise.copy()
    spike_date = s.index[100]
    s.loc[spike_date] = 40.0
    r = eda.outliers(s)
    assert r["n_flagged"] >= 1
    assert str(spike_date.date()) in [o["date"] for o in r["top"]]


def test_clean_series_has_few_outliers(white_noise):
    assert eda.outliers(white_noise)["share_flagged"] < 0.01


def test_mean_shift_detected_by_chow():
    rng = np.random.default_rng(6)
    n = 400
    idx = monthly_index(n, start="2005-01-01")
    x = rng.normal(0, 1, n)
    x[idx >= pd.Timestamp("2020-03-01")] += 8.0
    r = eda.structural_breaks(pd.Series(x, index=idx), 12)
    assert r["chow"]["COVID-19 shock"]["break_at_5pct"] is True


# ---------------------------------------------------------------------------
# Relationships
# ---------------------------------------------------------------------------


def test_cross_correlation_recovers_the_known_lead(leading_pair):
    lead, target = leading_pair
    r = eda.cross_correlation(lead, target, max_lag=12)
    assert r["peak_lead"] == 5
    assert r["leads_target"] is True
    assert abs(r["peak_corr"]) > 0.5


def test_granger_detects_a_real_relationship(leading_pair):
    lead, target = leading_pair
    assert eda.granger(lead, target, max_lag=8)["causes_at_5pct"] is True


def test_granger_rejects_an_unrelated_series(white_noise):
    rng = np.random.default_rng(7)
    other = pd.Series(rng.normal(0, 1, len(white_noise)), index=white_noise.index)
    r = eda.granger(other, white_noise, max_lag=4)
    assert r["best_pvalue"] > 0.01


def test_oos_gain_rewards_a_genuine_predictor(leading_pair):
    lead, target = leading_pair
    r = eda.oos_gain(lead, target, horizon=5, min_train=80)
    assert r["beats_benchmark"] is True
    assert r["rmse_ratio"] < 1.0


def test_oos_gain_does_not_reward_noise(white_noise):
    rng = np.random.default_rng(8)
    noise = pd.Series(rng.normal(0, 1, len(white_noise)), index=white_noise.index)
    r = eda.oos_gain(noise, white_noise, horizon=1, min_train=80)
    assert r["rmse_ratio"] >= 0.98


# ---------------------------------------------------------------------------
# Redundancy
# ---------------------------------------------------------------------------


def test_duplicate_is_flagged(white_noise):
    shortlist = pd.DataFrame({"twin": white_noise * 1.02 + 0.5})
    r = eda.redundancy(white_noise, shortlist, "candidate")
    assert r["max_abs_corr"] > 0.99
    assert "near-duplicate" in r["verdict"]


def test_independent_variable_passes(white_noise):
    rng = np.random.default_rng(9)
    shortlist = pd.DataFrame(
        {"unrelated": rng.normal(0, 1, len(white_noise))}, index=white_noise.index
    )
    r = eda.redundancy(white_noise, shortlist, "candidate")
    assert r["max_abs_corr"] < 0.3
    assert "independent" in r["verdict"]


def test_redundancy_without_shortlist(white_noise):
    assert eda.redundancy(white_noise, None, "candidate")["applicable"] is False


# ---------------------------------------------------------------------------
# Transform choice
# ---------------------------------------------------------------------------


def test_rate_series_gets_differenced():
    """An I(1) series whose values look like a rate is differenced, not grown."""
    rng = np.random.default_rng(12)
    n = 300
    # Wanders around 7%, as an unemployment rate does.
    s = pd.Series(7 + np.cumsum(rng.normal(0, 0.15, n)), index=monthly_index(n))
    panel = eda.transform_panel(s, 12)
    integ = eda.integration_order(panel)
    seas = eda.seasonality(s, 12)
    choice = eda.choose_transform(panel, integ, seas, units_hint="Unemployment rate, percent")
    assert choice["transform"] == "diff"
    assert choice["read_as"] == "percent"


def test_exchange_rate_is_not_treated_as_a_percentage():
    assert eda._looks_like_rate("USD/CAD exchange rate") is False
    assert eda._looks_like_rate("Unemployment rate, percent") is True
    assert eda._looks_like_rate("Consumer price index") is False


def test_explicit_percentage_wording_beats_the_word_index():
    """Valet labels the CPI y/y series as a change in an index; it is still a rate."""
    assert eda._looks_like_rate(
        "Total CPI, percentage change year-over-year (unadjusted)"
    ) is True


def test_data_overrides_misleading_metadata():
    """CPI-trim is published as a y/y rate but described only via its price index.

    Taking y/y of it would difference an already-differenced series.
    """
    idx = monthly_index(300)
    rng = np.random.default_rng(11)
    trim = pd.Series(2.0 + rng.normal(0, 0.5, 300).cumsum() * 0.02, index=idx)
    hint = "CPI-trim The monthly value of the trim component of the Consumer Price Index"
    assert eda._looks_like_rate(hint, trim) is True


def test_dollar_level_is_not_a_rate_despite_annual_rates_wording():
    """StatCan stamps 'seasonally adjusted at annual rates' onto dollar levels."""
    idx = monthly_index(300)
    gdp = pd.Series(np.linspace(1_200_000, 2_300_000, 300), index=idx)
    hint = "Canada;Seasonally adjusted at annual rates;Chained (2017) dollars;All industries"
    assert eda._looks_like_rate(hint, gdp) is False


def test_price_index_is_not_a_rate():
    idx = monthly_index(300)
    cpi = pd.Series(np.linspace(80, 170, 300), index=idx)
    assert eda._looks_like_rate("Canada;All-items", cpi) is False


def test_percent_verdict_is_none_when_data_is_ambiguous():
    assert eda._percent_data_verdict(pd.Series([1.0, 2.0], index=monthly_index(2))) is None


def test_units_override_forces_the_reading(random_walk):
    panel = eda.transform_panel(random_walk, 12)
    integ = eda.integration_order(panel)
    seas = eda.seasonality(random_walk, 12)
    forced_pct = eda.choose_transform(panel, integ, seas, units="percent")
    assert forced_pct["transform"] == "diff"
    assert forced_pct["read_as"] == "percent"
    as_level = eda.choose_transform(panel, integ, seas, units="index")
    assert as_level["read_as"] == "index or price level"
    assert as_level["transform"] != "diff"


def test_stationary_series_stays_in_levels(white_noise):
    panel = eda.transform_panel(white_noise, 12)
    integ = eda.integration_order(panel)
    seas = eda.seasonality(white_noise, 12)
    assert eda.choose_transform(panel, integ, seas)["transform"] == "level"


# ---------------------------------------------------------------------------
# End to end
# ---------------------------------------------------------------------------


def test_analyze_and_save_offline(tmp_path, random_walk):
    """Full pipeline with no targets, so the test never touches the network."""
    var = eda.Variable(name="Synthetic test series", series=random_walk,
                       source="synthetic", units="index")
    result = eda.analyze(var, target_keys=[], verbose=False)

    assert result["verdict"]["integration_order"] == "I(1)"
    assert result["coverage"]["n_obs"] == len(random_walk)
    assert result["coverage"]["n_gaps"] == 0

    paths = eda.save(result, tmp_path, figures=True)
    assert paths["report"].exists()
    assert paths["summary"].exists()
    assert len(paths["figures"]) >= 4
    for fig in paths["figures"]:
        assert (tmp_path / fig).exists()

    report = paths["report"].read_text(encoding="utf-8")
    for heading in ("## Verdict", "## 3. Stationarity", "## 9. Redundancy"):
        assert heading in report


def test_summary_json_is_serialisable(tmp_path, random_walk):
    var = eda.Variable(name="Synthetic", series=random_walk, source="synthetic")
    result = eda.analyze(var, target_keys=[], verbose=False)
    paths = eda.save(result, tmp_path, figures=False)
    loaded = json.loads(paths["summary"].read_text(encoding="utf-8"))
    assert "verdict" in loaded
    # Cached pandas objects are stripped rather than crashing the encoder.
    assert "_panel" not in loaded
    assert "_series" not in loaded


def test_analyze_rejects_a_series_that_is_too_short():
    s = pd.Series(np.arange(10, dtype=float), index=monthly_index(10))
    with pytest.raises(ValueError, match="at least 24"):
        eda.analyze(eda.Variable(name="tiny", series=s), target_keys=[], verbose=False)


def test_gaps_are_detected():
    n = 120
    s = pd.Series(np.arange(n, dtype=float), index=monthly_index(n))
    s = s.drop(s.index[40:46])
    var = eda.Variable(name="gappy", series=s)
    cov = eda.coverage(var, eda.infer_frequency(pd.DatetimeIndex(s.index)))
    assert cov["n_gaps"] == 1
    assert cov["gaps"][0]["missing_periods"] == 6


def test_weekends_are_not_gaps():
    """A business-daily series should not report a gap every weekend."""
    idx = pd.bdate_range("2020-01-01", periods=400)
    s = pd.Series(np.arange(len(idx), dtype=float), index=idx)
    var = eda.Variable(name="bdaily", series=s)
    cov = eda.coverage(var, eda.infer_frequency(pd.DatetimeIndex(idx)))
    assert cov["n_gaps"] == 0


# ---------------------------------------------------------------------------
# Targets registry
# ---------------------------------------------------------------------------


def test_fred_targets_skipped_without_a_key(monkeypatch):
    from govchallenge import targets as tg

    monkeypatch.delenv("FRED_API_KEY", raising=False)
    chosen, skipped = tg.resolve(["cpi", "us_cpi"])
    assert [t.key for t in chosen] == ["cpi"]
    assert any("FRED_API_KEY" in m for m in skipped)


def test_fred_targets_included_with_a_key(monkeypatch):
    from govchallenge import targets as tg

    monkeypatch.setenv("FRED_API_KEY", "dummy-key-for-test")
    chosen, skipped = tg.resolve(["cpi", "us_cpi"])
    assert {t.key for t in chosen} == {"cpi", "us_cpi"}
    assert skipped == []


def test_unknown_target_reported(monkeypatch):
    from govchallenge import targets as tg

    chosen, skipped = tg.resolve(["not_a_real_target"])
    assert chosen == []
    assert any("unknown target" in m for m in skipped)
