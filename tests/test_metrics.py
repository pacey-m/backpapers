"""Metrics on series with known answers."""
import math

import numpy as np
import pandas as pd
import pytest

from engine import metrics
from helpers import synth_market

T = pd.Timestamp


def series(values, start="2018-01-02"):
    idx = pd.bdate_range(start, periods=len(values))
    return pd.Series(values, index=idx, dtype=float)


def test_sharpe_alternating_series():
    a, b, n = 0.01, -0.005, 500
    r = series([a, b] * n)
    m, half = (a + b) / 2, (a - b) / 2
    sd = math.sqrt(2 * n * half ** 2 / (2 * n - 1))
    assert metrics.sharpe(r) == pytest.approx(m / sd * math.sqrt(252))
    st = metrics.compute_stats(r)
    assert st["sharpe"] == pytest.approx(m / sd * math.sqrt(252))
    assert st["vol"] == pytest.approx(sd * math.sqrt(252))


def test_max_drawdown_dates():
    r = series([0.1, -0.2, 0.125, 0.2222222222])  # NAV 1.1, 0.88, 0.99, 1.21
    dd, start, end = metrics.max_drawdown(r)
    assert dd == pytest.approx(-0.2)
    assert start == f"{r.index[0]:%Y-%m-%d}" and end == f"{r.index[1]:%Y-%m-%d}"
    # A loss on day one is measured from the starting NAV of 1.0.
    dd2, s2, e2 = metrics.max_drawdown(series([-0.1, 0.05]))
    assert dd2 == pytest.approx(-0.1) and s2 == e2


def test_cagr_calendar_years():
    r = pd.Series([0.0, 0.21], index=[T("2018-01-01"), T("2020-01-01")])
    st = metrics.compute_stats(r)
    assert st["total_return"] == pytest.approx(0.21)
    assert st["cagr"] == pytest.approx(1.21 ** (365.25 / 730) - 1)


def test_turnover_and_breakeven():
    r = series([0.001] * 252 + [0.001])            # ~ one calendar year
    trades = pd.Series(0.0, index=r.index)
    trades.iloc[::21] = 0.5                          # 13 trades of 50%
    st = metrics.compute_stats(r, trades=trades, gross=r)
    yrs = (r.index[-1] - r.index[0]).days / 365.25
    assert st["turnover"] == pytest.approx(13 * 0.5 / yrs)
    assert st["breakeven_bps"] == pytest.approx(0.001 * 252 / st["turnover"] * 1e4)
    # No excess return -> no breakeven.
    assert metrics.compute_stats(r * 0, trades=trades)["breakeven_bps"] is None


def test_psr_and_dsr_sanity():
    rng = np.random.default_rng(0)
    good = series(rng.normal(0.002, 0.01, 2000))
    flat = series(np.tile([0.01, -0.01], 1000))
    assert metrics.compute_stats(good)["psr"] > 0.99
    assert metrics.compute_stats(flat)["psr"] == pytest.approx(0.5, abs=0.02)
    # DSR needs at least two trials
    assert metrics.dsr_threshold([0.05]) is None
    sr0 = metrics.dsr_threshold([0.01, 0.05, 0.03, -0.02])
    assert sr0 > 0
    st = metrics.compute_stats(good, trial_daily_sharpes=[0.01, 0.05, 0.03, -0.02])
    assert st["deflated_sharpe"] < st["psr"]


def test_stats_have_all_keys_and_no_nan():
    st = metrics.compute_stats(series([0.0] * 10))
    assert set(st) == set(metrics.STAT_KEYS)
    for v in st.values():
        assert v is None or isinstance(v, str) or math.isfinite(v)


def test_factor_regression_recovers_beta():
    mkt = synth_market(factors=True)
    ff = mkt.factors
    r = 0.7 * ff["Mkt-RF"] + 0.3 * ff["MOM"]
    out = metrics.factor_regression(r[r.index >= "2017-01-01"], ff)
    assert out["betas"]["Mkt-RF"]["beta"] == pytest.approx(0.7, abs=1e-6)
    assert out["betas"]["MOM"]["beta"] == pytest.approx(0.3, abs=1e-6)
    assert out["n_obs"] >= 250
    assert metrics.factor_regression(r.iloc[:100], ff) is None  # too few observations


def test_decay_block_post_sample():
    r = series([0.001, -0.0005] * 300, start="2018-01-02")
    meta = {"paper": {"year": 2010, "sample_end": 2018, "reported": {"sharpe": 1.0}}}
    d = metrics.decay_block(meta, r)
    assert d["post_sample_start"] >= "2019-01-01"
    oos = d["oos_sharpe"]
    assert d["delta"] == pytest.approx(oos - 1.0) and d["ratio"] == pytest.approx(oos)


def test_publication_splits_in_and_out_of_sample():
    """Published 2019: 2018-2019 is in sample, out of sample starts with the first 2020 session."""
    r = series(list(np.random.default_rng(1).normal(0.0005, 0.01, 800)), start="2018-01-02")
    bench = r * 0.5
    meta = {"paper": {"year": 2019, "sample_end": 2016, "reported": {"sharpe": 2.0}}}
    d = metrics.decay_block(meta, r, bench)
    isb, oos = d["in_sample"], d["out_of_sample"]
    first_2020 = f"{r.index[r.index >= '2020-01-01'][0]:%Y-%m-%d}"   # the helper uses weekdays, not NYSE sessions
    assert isb["start"] == "2018-01-02" and isb["end"] == "2019-12-31"
    assert oos["start"] == d["oos_start"] == first_2020 and oos["end"] == f"{r.index[-1]:%Y-%m-%d}"
    assert isb["days"] + oos["days"] == len(r)
    post = r[r.index >= "2020-01-01"]
    assert d["oos_sharpe"] == pytest.approx(metrics.sharpe(post)) and oos["sharpe"] == d["oos_sharpe"]
    assert d["delta"] == pytest.approx(d["oos_sharpe"] - 2.0)
    assert oos["benchmark_sharpe"] == pytest.approx(metrics.sharpe(post * 0.5))
    assert d["post_sample_start"] == "2018-01-02"   # the paper's data ended in 2016: secondary figure differs


def test_old_paper_is_all_out_of_sample_and_benchmark_too():
    r = series([0.001, -0.0005] * 100, start="2018-01-02")
    d = metrics.decay_block({"paper": {"year": 2007}}, r)
    assert d["in_sample"] is None and d["out_of_sample"]["days"] == len(r) and d["oos_start"] == "2018-01-02"
    d = metrics.decay_block({"paper": None}, r)               # benchmark: no paper
    assert d["in_sample"] is None and d["out_of_sample"]["days"] == len(r)


def test_short_or_missing_out_of_sample_has_no_ratios():
    r = series([0.001, -0.0005] * 100, start="2018-01-02")       # ends in 2018-10
    d = metrics.decay_block({"paper": {"year": 2018, "reported": {"sharpe": 1.0}}}, r)
    assert d["out_of_sample"] is None and d["oos_start"] is None and d["oos_sharpe"] is None
    assert d["delta"] is None and d["in_sample"]["days"] == len(r)
    d = metrics.decay_block({"paper": {"year": 2017}}, r.iloc[:30])   # 30 sessions < OOS_MIN_DAYS
    oos = d["out_of_sample"]
    assert oos["days"] == 30 and oos["sharpe"] is None and oos["cagr"] is None
    assert oos["total_return"] is not None and oos["max_drawdown"] is not None


def test_decay_without_returns_keeps_paper_fields():
    d = metrics.decay_block({"paper": {"year": 2001, "sample_end": 1999, "reported": {"sharpe": 0.5}}}, None)
    assert d["paper_sharpe"] == 0.5 and d["publication_year"] == 2001 and d["out_of_sample"] is None


def test_dsr_threshold_is_not_set_by_a_few_disasters():
    rng = np.random.default_rng(0)
    normal = list(rng.normal(0.02, 0.03, 500))
    calm = metrics.dsr_threshold(normal)
    with_disasters = metrics.dsr_threshold(normal + [-3.6, -1.8, -1.3])      # Sharpe -58, -28, -20 a year
    assert with_disasters == pytest.approx(calm, rel=0.05)
    assert calm == pytest.approx(0.03 * 3.04, rel=0.15)                      # as with the standard deviation


def test_decay_block_uses_the_noted_sharpe_only_when_nothing_was_checked():
    r = synth_returns_for_decay()
    noted = {"sharpe": 1.3, "annual_return": None, "annual_vol": None, "source_note": "Abstract"}
    d = metrics.decay_block({"paper": {"year": 2010, "noted": noted}}, r)
    assert d["paper_sharpe"] == 1.3 and d["paper_sharpe_checked"] is False
    assert d["delta"] == pytest.approx(d["oos_sharpe"] - 1.3)
    checked = {"sharpe": 0.8, "source_note": "Table 2"}
    d = metrics.decay_block({"paper": {"year": 2010, "noted": noted, "reported": checked}}, r)
    assert d["paper_sharpe"] == 0.8 and d["paper_sharpe_checked"] is True


def synth_returns_for_decay():
    days = pd.bdate_range("2018-01-01", periods=600)
    return pd.Series(np.random.default_rng(1).normal(0.0005, 0.01, len(days)), index=days)


def test_sharpe_above_cash_subtracts_what_the_invested_money_could_have_earned():
    r = series([0.01, -0.005] * 200)
    st = metrics.compute_stats(r, funding=pd.Series(0.0001, index=r.index))
    assert st["sharpe"] == pytest.approx(metrics.sharpe(r))
    assert st["sharpe_above_cash"] == pytest.approx(metrics.sharpe(r - 0.0001))
    assert metrics.compute_stats(r)["sharpe_above_cash"] is None


def test_alpha_is_measured_on_the_return_above_cash():
    """A fund that is only the market has no alpha, whatever the cash rate is."""
    ff = synth_market(factors=True, rf=0.0002).factors
    held = ff["Mkt-RF"] + ff["RF"] + np.random.default_rng(3).normal(0, 1e-6, len(ff))
    out = metrics.factor_regression((held - ff["RF"]).loc["2017-01-01":], ff)
    assert out["alpha_annual"] == pytest.approx(0.0, abs=1e-4)
