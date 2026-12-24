"""Crypto (24/7 calendar): calendar, accounting, borrowing, stats, intraday, validation, report, ledger, Coinbase cache."""
import json
import math

import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import calendar as cal
from engine import config, costs, download, ledger, metrics, report, store
from engine import library as lib
from engine import intraday as intra
from engine.data import make_market
from engine.interface import BaseStrategy
from engine.loader import discover
from engine.validate import intraday_interface_problems
from helpers import strategy_code, synth_market, valid_meta, write_strategy

T = pd.Timestamp


def make(universe, w, rebalance="D", lookback=3, times=(), bar="1Min"):
    """A strategy instance; ``w`` is a dict or a function (prices, ctx) -> weights."""
    class S(BaseStrategy):
        pass
    S.universe, S.rebalance, S.lookback = list(universe), rebalance, lookback
    S.decision_times, S.bar = list(times), bar
    S.weights = lambda self, prices, ctx: w(prices, ctx) if callable(w) else dict(w)
    return S()


# --------------------------------------------------------------------------- #
# calendar
# --------------------------------------------------------------------------- #
def test_crypto_calendar_has_every_day_and_closes_at_midnight_utc():
    assert list(cal.sessions("2018-01-05", "2018-01-08", cal.CRYPTO)) == [
        T("2018-01-05"), T("2018-01-06"), T("2018-01-07"), T("2018-01-08")]
    # Day D closes at 24:00 UTC and counts as completed SESSION_SETTLE_MINUTES (30) later.
    assert cal.last_completed_session(T("2026-12-05 00:20"), cal.CRYPTO) == T("2026-12-03")
    assert cal.last_completed_session(T("2026-12-05 00:30"), cal.CRYPTO) == T("2026-12-04")
    assert cal.next_session(T("2018-01-06"), cal.CRYPTO) == T("2018-01-07")
    f = cal.calendar_frame("2018-01-01", "2018-02-28", cal.CRYPTO)
    assert f.loc["2018-01-07", "is_week_end"] and not f.loc["2018-01-05", "is_week_end"]   # weeks end on Sunday
    assert f.loc["2018-01-31", "is_month_end"] and f.loc["2018-01-31", "session_of_month"] == 31
    assert f.loc["2018-02-28", "is_month_end"]


def test_the_calendar_comes_from_the_tickers():
    assert cal.is_crypto("BTC-USD") and not cal.is_crypto("EURUSD=X") and not cal.is_crypto("SPY")
    assert cal.calendar_of(["BTC-USD", "ETH-USD"]) == "crypto"
    assert cal.calendar_of(["SPY", "EURUSD=X"]) == "nyse"
    with pytest.raises(ValueError, match="mixes"):
        cal.calendar_of(["BTC-USD", "SPY"])


# --------------------------------------------------------------------------- #
# daily backtest
# --------------------------------------------------------------------------- #
def test_crypto_backtest_earns_every_day_with_crypto_costs():
    mkt = synth_market(("BTC-USD",), start="2017-06-01", end="2018-03-31", daily_returns={"BTC-USD": 0.001})
    res = bt.run_backtest(make(["BTC-USD"], {"BTC-USD": 1.0}, "M"), mkt)
    assert res.calendar == "crypto" and res.periods_per_year == 365
    assert res.returns.index[0] == T("2018-01-01") and T("2018-01-06") in res.returns.index   # a Saturday
    assert len(res.returns) == 90                                                              # Jan 1 .. Mar 31
    np.testing.assert_allclose(res.returns, 0.001, atol=1e-12)
    assert costs.of(mkt, ["BTC-USD"]).trade.tolist() == [config.CRYPTO_COST_BPS / 1e4]


def test_young_coin_starts_the_backtest_late_on_calendar_days():
    mkt = synth_market(("BTC-USD", "SOL-USD"), start="2017-06-01", end="2024-12-31", seed=4)
    mkt.prices.loc[mkt.prices.index < T("2020-04-10"), "SOL-USD"] = np.nan     # listed in 2020
    res = bt.run_backtest(make(["BTC-USD", "SOL-USD"], {"BTC-USD": 0.5, "SOL-USD": 0.5}, "M", lookback=30), mkt)
    # 30 days of lookback from 2020-04-10, then the 1-day execution lag: every day counts on this calendar
    assert res.returns.index[0] == T("2020-04-10") + pd.Timedelta(days=31)
    assert res.start_note.startswith("SOL-USD is priced only from 2020-04-10")
    # three years needed: a coin listed in mid-2022 leaves too little
    mkt.prices.loc[mkt.prices.index < T("2022-06-01"), "SOL-USD"] = np.nan
    with pytest.raises(bt.StrategyError, match="MIN_BACKTEST_YEARS"):
        bt.run_backtest(make(["BTC-USD", "SOL-USD"], {"BTC-USD": 1.0}, "M", lookback=30), mkt)


def test_strategies_run_on_the_calendar_of_their_universe():
    nyse = synth_market(("SPY",), start="2017-06-01", end="2018-03-29", seed=1)
    nyse.crypto = synth_market(("BTC-USD",), start="2017-06-01", end="2018-03-31", seed=2)
    assert bt.run_backtest(make(["BTC-USD"], {"BTC-USD": 1.0}, "M"), nyse).calendar == "crypto"
    assert bt.run_backtest(make(["SPY"], {"SPY": 1.0}, "M"), nyse).calendar == "nyse"
    with pytest.raises(bt.StrategyError, match="mixes"):
        bt.run_backtest(make(["BTC-USD", "SPY"], {"SPY": 1.0}, "M"), nyse)
    nyse.crypto = None
    with pytest.raises(bt.StrategyError, match="no crypto market"):
        bt.run_backtest(make(["BTC-USD"], {"BTC-USD": 1.0}, "M"), nyse)


def test_crypto_shorts_and_leverage_pay_the_borrow_rate():
    flat = {"BTC-USD": 0.0, "ETH-USD": 0.0}
    mkt = synth_market(("BTC-USD", "ETH-USD"), start="2017-06-01", end="2018-02-28", daily_returns=flat)
    daily = config.CRYPTO_BORROW_SPREAD_BPS / 1e4 / 365
    short = bt.run_backtest(make(["BTC-USD", "ETH-USD"], {"BTC-USD": -1.0}, "M"), mkt, cost_bps=0.0)
    assert short.returns.iloc[0] == pytest.approx(-daily, rel=1e-12)
    lev = bt.run_backtest(make(["BTC-USD", "ETH-USD"], {"BTC-USD": 1.5}, "M"), mkt, cost_bps=0.0)
    assert lev.returns.iloc[0] == pytest.approx(-0.5 * daily, rel=1e-12)
    stocks = synth_market(("A",), start="2017-06-01", end="2018-02-28", daily_returns={"A": 0.0})
    short = bt.run_backtest(make(["A"], {"A": -1.0}, "M"), stocks, cost_bps=0.0)
    assert short.returns.iloc[0] == pytest.approx(-config.SHORT_BORROW_BPS / 1e4 / 252, rel=1e-12)


# --------------------------------------------------------------------------- #
# statistics
# --------------------------------------------------------------------------- #
def test_to_sessions_folds_the_weekend_into_monday():
    r = pd.Series([0.01, 0.02, 0.03, 0.04, 0.05], index=cal.sessions("2018-01-05", "2018-01-09", cal.CRYPTO))
    s = metrics.to_sessions(r, cal.sessions("2018-01-05", "2018-01-09"))   # Fri, Mon, Tue
    assert list(s.index) == [T("2018-01-05"), T("2018-01-08"), T("2018-01-09")]
    np.testing.assert_allclose(s.to_numpy(), [0.01, 1.02 * 1.03 * 1.04 - 1, 0.05])


def test_annualisation_uses_365_days_for_crypto():
    idx = cal.sessions("2018-01-01", "2019-02-04", cal.CRYPTO)
    r = pd.Series(np.random.default_rng(0).normal(0.001, 0.02, len(idx)), index=idx)
    s = metrics.compute_stats(r, periods=365)
    assert s["vol"] == pytest.approx(r.std() * math.sqrt(365))
    assert s["sharpe"] == pytest.approx(r.mean() / r.std() * math.sqrt(365))
    # deflated-Sharpe inputs are per NYSE session
    assert metrics.daily_sharpe(r, 365) == pytest.approx(r.mean() / r.std() * math.sqrt(365 / 252))


# --------------------------------------------------------------------------- #
# intraday
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="module")
def cmkt():
    return synth_market(tickers=("BTC-USD",), start="2017-12-01", end="2018-01-20", seed=3, intraday=True)


def test_crypto_intraday_close_order_fills_one_minute_into_the_next_day(cmkt):
    s = make(["BTC-USD"], lambda p, ctx: {} if ctx.is_close else {"BTC-USD": 1.0}, "I", 5, ["03:00", "close"])
    res = bt.run_backtest(s, cmkt, cost_bps=0.0)
    assert res.calendar == "crypto" and res.returns.index[0] == T("2018-01-01")
    raw = cmkt.intraday.raw["BTC-USD"]["close"]
    # Saturday Jan 6: still long from Friday 03:01 until Friday's "close" order fills at 00:01,
    # flat until the 03:00 decision fills at 03:01, long again through 24:00.
    exp = raw[T("2018-01-06 00:01")] / raw[T("2018-01-06 00:00")] * raw[T("2018-01-07 00:00")] / raw[T("2018-01-06 03:01")]
    assert res.returns.loc["2018-01-06"] == pytest.approx(exp - 1, abs=1e-12)
    assert res.holdings.loc["2018-01-06", "BTC-USD"] == pytest.approx(1.0)
    assert T("2018-01-06 03:00") in res.decisions and T("2018-01-07 00:00") in res.decisions


def test_crypto_intraday_interface_rules():
    ok = make(["BTC-USD", "ETH-USD"], {}, "I", 5, ["00:05", "09:00", "close-1", "close"])
    assert intraday_interface_problems(type(ok)) == []
    bad = make(["BTC-USD", "SOL-USD"], {}, "I", 5, ["00:00", "close-1440"])
    problems = " | ".join(intraday_interface_problems(type(bad)))
    assert "SOL-USD" in problems and "00:00" in problems and "1..1439" in problems


# --------------------------------------------------------------------------- #
# report and ledger
# --------------------------------------------------------------------------- #
def test_report_uses_the_bitcoin_benchmark_and_nyse_sessions_for_cross_views(tmp_path):
    sdir = tmp_path / "strategies"
    write_strategy(sdir, config.BENCHMARK_ID, strategy_code(["SPY"], "return {'SPY': 1.0}"),
                   valid_meta(config.BENCHMARK_ID, ["SPY"], is_benchmark=True))
    write_strategy(sdir, config.CRYPTO_BENCHMARK_ID, strategy_code(["BTC-USD"], "return {'BTC-USD': 1.0}"),
                   valid_meta(config.CRYPTO_BENCHMARK_ID, ["BTC-USD"], is_benchmark=True))
    write_strategy(sdir, "coin-a-2010", strategy_code(["BTC-USD", "ETH-USD"],
                   "return {'BTC-USD': 0.5, 'ETH-USD': -0.5}", rebalance="W"),
                   valid_meta("coin-a-2010", ["BTC-USD", "ETH-USD"], rebalance="W"))
    write_strategy(sdir, "stock-b-2011", strategy_code(["SPY"], "return {'SPY': 0.5}"), valid_meta("stock-b-2011", ["SPY"]))
    write_strategy(sdir, "mixed-c-2012", strategy_code(["SPY", "BTC-USD"], "return {'SPY': 0.5}"),
                   valid_meta("mixed-c-2012", ["SPY", "BTC-USD"]))
    nyse = synth_market(("SPY",), start="2016-06-01", end="2019-03-29", seed=7, factors=True)
    nyse.crypto = synth_market(("BTC-USD", "ETH-USD"), start="2016-06-01", end="2019-03-31", seed=8)
    runs = lib.run_library(discover(sdir), nyse)
    status = {r.id: r.status for r in runs}
    assert status["coin-a-2010"] == "active" and status["mixed-c-2012"] == "failed"
    out, led = tmp_path / "results", tmp_path / "ledger"
    report.write_results(runs, nyse, out_dir=out, ledger_dir=led)

    coin = json.loads((out / "strategies" / "coin-a-2010.json").read_text(encoding="utf-8"))
    b = coin["backtest"]
    assert (b["calendar"], b["periods_per_year"], b["benchmark_id"]) == ("crypto", 365, config.CRYPTO_BENCHMARK_ID)
    assert b["cost_bps"] == pytest.approx(config.CRYPTO_COST_BPS, rel=0.01)
    assert b["equity"]["dates"][0] == "2018-01-01" and "2018-01-06" in b["equity"]["dates"]
    assert len(b["equity"]["benchmark"]) == len(b["equity"]["values"])
    assert coin["factors"] is not None                       # regressed on NYSE sessions
    stock = json.loads((out / "strategies" / "stock-b-2011.json").read_text(encoding="utf-8"))["backtest"]
    assert (stock["calendar"], stock["benchmark_id"]) == ("nyse", config.BENCHMARK_ID)

    ret = json.loads((out / "returns.json").read_text(encoding="utf-8"))
    assert ret["dates"][0] == "2018-01-02" and "2018-01-06" not in ret["dates"]
    run = next(r for r in runs if r.id == "coin-a-2010")
    expected = metrics.to_sessions(run.result.returns, pd.DatetimeIndex(ret["dates"]))
    np.testing.assert_allclose(ret["series"]["coin-a-2010"], expected.to_numpy(), rtol=1e-5)
    corr = json.loads((out / "correlation.json").read_text(encoding="utf-8"))
    assert {"coin-a-2010", "stock-b-2011"} <= set(corr["ids"])
    rows = {r["id"]: r for r in json.loads((out / "index.json").read_text(encoding="utf-8"))["strategies"]}
    assert rows["coin-a-2010"]["calendar"] == "crypto" and rows["stock-b-2011"]["calendar"] == "nyse"


def test_the_ledger_records_every_crypto_day(tmp_path):
    full = synth_market(("BTC-USD",), start="2017-06-01", end="2018-03-31", seed=9)

    def cut(end):
        idx = full.prices.index[full.prices.index <= end]
        return make_market(full.prices.loc[idx], 0.0, calendar="crypto")

    s = make(["BTC-USD"], {"BTC-USD": 1.0}, "M")
    reg = {}
    m = cut("2018-03-02")                                    # Friday
    ledger.track_strategy(reg, "c", "h", s, m, bt.run_backtest(s, m), tmp_path)
    assert reg["c"]["versions"][0]["settings"]["calendar"] == "crypto"
    nyse = synth_market(("SPY",), start="2017-06-01", end="2018-03-05", seed=1)
    nyse.crypto = cut("2018-03-05")                          # Monday: the NYSE market carries crypto along
    n, _ = ledger.track_strategy(reg, "c", "h", s, nyse, bt.run_backtest(s, nyse), tmp_path)
    rows = ledger.read_rows(tmp_path, "c")
    assert n == 3 and list(rows.index) == [T("2018-03-03"), T("2018-03-04"), T("2018-03-05")]
    assert len(reg["c"]["versions"]) == 1


# --------------------------------------------------------------------------- #
# Coinbase data
# --------------------------------------------------------------------------- #
def fake_coinbase(calls):
    """Coinbase-shaped answers: newest first, [time, low, high, open, close, volume]; every 7th minute has no trade."""
    def fetch(path, params):
        calls.append(params["start"])
        t, e = T(params["start"].rstrip("Z")), T(params["end"].rstrip("Z"))
        out = []
        while t <= e:
            if t.minute % 7:
                secs = int((t - T("1970-01-01")) // pd.Timedelta(seconds=1))
                p = 100.0 + (secs // 60) % 50
                out.append([secs, p - 1, p + 1, p, p + 0.5, 2.0])
            t += pd.Timedelta(minutes=1)
        return out[::-1]
    return fetch


def test_coinbase_minutes_are_downloaded_once_and_read_back(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CRYPTO_INTRADAY_DATA_START", "2018-01-30")
    calls = []
    fetch = fake_coinbase(calls)
    assert download.minutes(config.CACHE_DIR, "crypto", ["BTC-USD"], T("2018-02-01"), fetch) == []
    df = store.read_minutes(config.CACHE_DIR, "crypto", "BTC-USD")
    # Jan 30 .. Feb 1: bars END 00:01 .. 24:00; bars starting at a minute divisible by 7 had no trade
    assert df.index[0] == T("2018-01-30 00:02") and df.index[-1] == T("2018-02-02 00:00")
    assert len(df) == 3 * 24 * 51
    row = df.loc[T("2018-01-30 00:02")]
    assert row["low"] == row["open"] - 1 and row["high"] == row["open"] + 1 and row["close"] == row["open"] + 0.5
    folder = config.CACHE_DIR / "minute" / "crypto" / "BTC-USD"
    assert sorted(p.name for p in folder.glob("*.parquet")) == ["2018-01.parquet", "2018-02.parquet"]
    assert len(calls) == 15                                  # 300 minutes per request
    calls.clear()
    download.minutes(config.CACHE_DIR, "crypto", ["BTC-USD"], T("2018-02-02"), fetch)
    assert calls and all(c.startswith("2018-02-02") for c in calls)     # only the new day
    data = intra.load(["BTC-USD"], T("2018-02-02"), calendar="crypto")
    assert data.raw["BTC-USD"].index[-1] == T("2018-02-03 00:00") and len(data.raw["BTC-USD"]) == 4 * 24 * 51
    assert data.continuous and (data.sessions["minutes"] == 1440).all() and len(data.sessions) == 4
