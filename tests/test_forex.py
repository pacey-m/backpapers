"""Forex (24/5 calendar): pairs, calendar, ECB crosses, carry, accounting, validation, intraday, Dukascopy cache."""
import io
import lzma
import struct
import zipfile
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import calendar as cal
from engine import config, data, download, dukascopy, forex, ledger, store, web
from engine import library as lib
from engine import intraday as intra
from engine.data import make_market
from engine.interface import BaseStrategy
from engine.loader import discover
from engine.validate import intraday_interface_problems, validate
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


def flat_market(pairs, carry: dict[str, float], start="2017-06-01", end="2018-03-30"):
    """Forex market with constant prices and constant annual carry per pair."""
    idx = cal.sessions(start, end, cal.FOREX)
    px = pd.DataFrame(1.0, index=idx, columns=list(pairs))
    c = pd.DataFrame({p: carry.get(p, 0.0) for p in pairs}, index=idx)
    return make_market(px, calendar=cal.FOREX, carry=c)


# --------------------------------------------------------------------------- #
# pairs and calendar
# --------------------------------------------------------------------------- #
def test_pairs_follow_market_convention():
    assert {"EUR_USD", "USD_JPY", "GBP_USD", "EUR_GBP", "AUD_NZD", "USD_CHF", "EUR_JPY"} <= set(config.FOREX_PAIRS)
    assert "USD_EUR" not in config.FOREX_PAIRS and "JPY_USD" not in config.FOREX_PAIRS
    assert len(config.FOREX_PAIRS) == 45                     # every pair of ten currencies
    assert forex.split_pair("USD_JPY") == ("USD", "JPY")
    with pytest.raises(forex.ForexError, match="market order"):
        forex.split_pair("USD_EUR")


def test_forex_calendar_is_every_weekday():
    assert cal.is_forex("EUR_USD") and not cal.is_forex("EURUSD=X") and not cal.is_forex("BTC-USD")
    assert cal.calendar_of(["EUR_USD", "USD_JPY"]) == "forex"
    assert cal.calendar_of(["SPY", "EURUSD=X"]) == "nyse"      # Yahoo FX rates stay NYSE signals
    with pytest.raises(ValueError, match="mixes"):
        cal.calendar_of(["EUR_USD", "SPY"])
    with pytest.raises(ValueError, match="mixes"):
        cal.calendar_of(["EUR_USD", "BTC-USD"])
    days = cal.sessions("2018-12-21", "2018-12-27", cal.FOREX)
    assert list(days) == [T("2018-12-21"), T("2018-12-24"), T("2018-12-25"), T("2018-12-26"), T("2018-12-27")]
    f = cal.calendar_frame("2018-01-01", "2018-03-30", cal.FOREX)
    assert f.loc["2018-01-05", "is_week_end"] and not f.loc["2018-01-04", "is_week_end"]   # Friday
    assert f.loc["2018-03-30", "is_month_end"]                                            # Good Friday: still a session
    assert cal.next_session(T("2018-01-05"), cal.FOREX) == T("2018-01-08")


def test_forex_day_completes_when_the_ecb_publishes():
    # ECB publishes at 16:00 Frankfurt (15:00 UTC in winter); +30 minutes settle
    assert cal.last_completed_session(T("2026-12-04 15:20"), cal.FOREX) == T("2026-12-03")
    assert cal.last_completed_session(T("2026-12-04 15:35"), cal.FOREX) == T("2026-12-04")
    assert cal.last_completed_session(T("2026-12-06 12:00"), cal.FOREX) == T("2026-12-04")   # Sunday -> Friday
    assert cal.last_completed_session(T("2026-07-03 14:35"), cal.FOREX) == T("2026-07-03")   # summer: 14:00 UTC


# --------------------------------------------------------------------------- #
# ECB prices and FRED rates
# --------------------------------------------------------------------------- #
def ecb_zip(rows: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("eurofxref-hist.csv", "Date,USD,JPY,GBP,CHF,CAD,AUD,NZD,NOK,SEK,ZAR,\n" + rows)
    return buf.getvalue()


def test_ecb_crosses_give_pair_prices():
    rates = forex.parse_ecb(ecb_zip("2018-01-03,1.2,135.0,0.9,1.17,1.5,1.53,1.69,9.8,9.85,15.0,\n"
                                    "2018-01-02,1.25,140.0,0.8,1.17,1.5,1.53,1.69,9.8,9.85,15.0,\n"))
    assert set(rates.columns) == set(config.FOREX_CURRENCIES) and rates.index[0] == T("2018-01-02")
    assert forex.pair_prices(rates, "EUR_USD").iloc[-1] == pytest.approx(1.2)
    assert forex.pair_prices(rates, "USD_JPY").iloc[-1] == pytest.approx(135.0 / 1.2)       # JPY per USD
    assert forex.pair_prices(rates, "GBP_USD").iloc[0] == pytest.approx(1.25 / 0.8)         # USD per GBP
    assert forex.pair_prices(rates, "EUR_GBP").iloc[0] == pytest.approx(0.8)


def test_rates_are_used_only_once_known():
    days = pd.date_range("2018-01-01", "2018-04-30", freq="D")
    daily = pd.Series([1.0, 2.0], index=[T("2018-01-10"), T("2018-02-10")])
    monthly = pd.Series([3.0, 4.0], index=[T("2018-01-01"), T("2018-02-01")])
    r = forex.effective_rates({"USD": daily, "JPY": monthly}, {"USD": "D", "JPY": "M"}, days)
    assert np.isnan(r.loc["2018-01-10", "USD"]) and r.loc["2018-01-11", "USD"] == 1.0   # daily: from the next day
    assert r.loc["2018-02-11", "USD"] == 2.0
    assert np.isnan(r.loc["2018-02-28", "JPY"]) and r.loc["2018-03-01", "JPY"] == 3.0   # January's from March 1
    assert r.loc["2018-04-01", "JPY"] == 4.0


def test_carry_is_base_rate_minus_quote_rate():
    idx = cal.sessions("2018-01-01", "2018-01-31", cal.FOREX)
    rates = pd.DataFrame({c: 0.0 for c in config.FOREX_CURRENCIES}, index=pd.date_range("2017-12-01", "2018-01-31"))
    rates["USD"], rates["JPY"], rates["EUR"] = 2.5, -0.1, -0.4
    c = forex.carry_frame(["USD_JPY", "EUR_USD"], idx, rates=rates)
    assert c["USD_JPY"].iloc[0] == pytest.approx(0.026)
    assert c["EUR_USD"].iloc[0] == pytest.approx(-0.029)


# --------------------------------------------------------------------------- #
# accounting
# --------------------------------------------------------------------------- #
def test_positions_earn_carry_and_pay_the_markup():
    mkt = flat_market(["USD_JPY", "EUR_USD"], {"USD_JPY": 0.03, "EUR_USD": -0.02})
    fin = config.FOREX_FINANCING_SPREAD_BPS / 1e4 / 260
    long_ = bt.run_backtest(make(["USD_JPY", "EUR_USD"], {"USD_JPY": 1.0}, "M"), mkt, cost_bps=0.0)
    assert long_.calendar == "forex" and long_.periods_per_year == 260
    assert long_.returns.index[0] == T("2018-01-01")
    assert long_.returns.iloc[0] == pytest.approx(0.03 / 260 - fin, rel=1e-9)   # bought at the close before
    short = bt.run_backtest(make(["USD_JPY", "EUR_USD"], {"EUR_USD": -2.0}, "M"), mkt, cost_bps=0.0)
    assert short.returns.iloc[0] == pytest.approx(2 * 0.02 / 260 - 2 * fin, rel=1e-9)   # short a negative carry
    flat = bt.run_backtest(make(["USD_JPY", "EUR_USD"], {}, "M"), mkt, cost_bps=0.0)
    assert flat.returns.abs().max() == 0.0     # cash earns nothing, no markup without positions


def test_carry_known_the_day_before_is_what_a_day_earns():
    mkt = flat_market(["USD_JPY"], {})
    mkt.carry.loc[mkt.carry.index >= T("2018-01-10"), "USD_JPY"] = 0.26      # rate known from Jan 10's close
    res = bt.run_backtest(make(["USD_JPY"], {"USD_JPY": 1.0}, "M"), mkt, cost_bps=0.0)
    fin = config.FOREX_FINANCING_SPREAD_BPS / 1e4 / 260
    assert res.returns.loc["2018-01-10"] == pytest.approx(-fin, rel=1e-3)
    assert res.returns.loc["2018-01-11"] == pytest.approx(0.001 - fin, rel=1e-3)   # weight drifted a little


def test_strategies_see_the_carry_in_ctx():
    mkt = flat_market(["USD_JPY", "EUR_USD"], {"USD_JPY": 0.03, "EUR_USD": -0.02})
    seen = []

    def w(prices, ctx):
        seen.append(dict(ctx.carry))
        return {"USD_JPY": 1.0} if ctx.carry["USD_JPY"] > ctx.carry["EUR_USD"] else {}
    bt.run_backtest(make(["USD_JPY", "EUR_USD"], w, "M"), mkt)
    assert seen and seen[0] == {"USD_JPY": pytest.approx(0.03), "EUR_USD": pytest.approx(-0.02)}


def test_forex_runs_on_its_own_market():
    nyse = synth_market(("SPY",), start="2017-06-01", end="2018-03-29", seed=1)
    nyse.forex = synth_market(("EUR_USD",), start="2017-06-01", end="2018-03-30", seed=2)
    assert bt.run_backtest(make(["EUR_USD"], {"EUR_USD": 1.0}, "M"), nyse).calendar == "forex"
    nyse.forex = None
    with pytest.raises(bt.StrategyError, match="no forex market"):
        bt.run_backtest(make(["EUR_USD"], {"EUR_USD": 1.0}, "M"), nyse)


# --------------------------------------------------------------------------- #
# validation, ledger, report
# --------------------------------------------------------------------------- #
def test_validation_accepts_supported_pairs_only(tmp_path):
    mkt = synth_market(("EUR_USD", "USD_JPY"), start="2015-01-01", end="2019-06-28")
    code = strategy_code(["EUR_USD", "USD_JPY"], "return {'EUR_USD': 0.5, 'USD_JPY': -0.5}")
    write_strategy(tmp_path, "fx-a", code, valid_meta("fx-a", ["EUR_USD", "USD_JPY"]))
    report_, cls = validate(discover(tmp_path)[0], mkt)
    assert report_["passed"], report_
    bad = strategy_code(["USD_EUR"], "return {}")
    write_strategy(tmp_path, "fx-b", bad, valid_meta("fx-b", ["USD_EUR"]))
    report_, _ = validate([e for e in discover(tmp_path) if e.id == "fx-b"][0], mkt)
    iface = next(c for c in report_["checks"] if c["name"] == "interface")
    assert not iface["passed"] and "unsupported currency pairs" in iface["detail"]


def test_missing_rates_fail_data_coverage(tmp_path):
    mkt = synth_market(("EUR_USD",), start="2015-01-01", end="2019-06-28")
    mkt.carry_error = "interest rates for the rollover could not be loaded: offline"
    write_strategy(tmp_path, "fx-a", strategy_code(["EUR_USD"], "return {}"), valid_meta("fx-a", ["EUR_USD"]))
    report_, _ = validate(discover(tmp_path)[0], mkt)
    cov = next(c for c in report_["checks"] if c["name"] == "data_coverage")
    assert not cov["passed"] and "rollover" in cov["detail"]


def test_ledger_versions_record_the_forex_markup():
    s = ledger.version_settings("forex")
    assert s["calendar"] == "forex" and s["financing_spread_bps"] == config.FOREX_FINANCING_SPREAD_BPS
    assert ledger.version_settings()["financing_spread_bps"] == 0


def test_forex_strategies_are_compared_with_the_dollar_basket():
    assert config.CALENDARS["forex"]["benchmark_id"] == "fx-dollar-basket"
    assert "fx-dollar-basket" in lib.BENCHMARK_IDS
    assert lib.calendar_of_meta({"instruments": ["EUR_USD"]}) == "forex"


def test_ledger_tracks_a_forex_strategy(tmp_path):
    mkt = flat_market(["USD_JPY"], {"USD_JPY": 0.026}, end="2018-02-28")
    strat = make(["USD_JPY"], {"USD_JPY": 1.0}, "M")
    res = bt.run_backtest(strat, mkt, cost_bps=2.0)
    reg = {}
    early = make_market(mkt.prices.loc[:"2018-02-20"], calendar=cal.FOREX, carry=mkt.carry.loc[:"2018-02-20"])
    ledger.track_strategy(reg, "fx", "h1", strat, early, res, tmp_path)
    n, _ = ledger.track_strategy(reg, "fx", "h1", strat, mkt, res, tmp_path)
    rows = ledger.read_rows(tmp_path, "fx")
    assert n == 6 and list(rows.index)[0] == T("2018-02-21")                  # weekdays only
    fin = config.FOREX_FINANCING_SPREAD_BPS / 1e4 / 260
    # carry is paid in cash, so the position's weight shrinks a little each day until the next rebalance
    np.testing.assert_allclose(rows["ret"].astype(float), 0.026 / 260 - fin, rtol=2e-3)


# --------------------------------------------------------------------------- #
# intraday forex
# --------------------------------------------------------------------------- #
def test_forex_sessions_run_17_to_17_new_york():
    s = dukascopy.session_times("2018-01-05", "2018-01-09")
    assert list(s.index) == [T("2018-01-05"), T("2018-01-08"), T("2018-01-09")]
    assert s.loc["2018-01-08", "open"] == T("2018-01-07 17:00")             # Monday opens Sunday 17:00
    assert (s["minutes"] == 1440).all()
    o = s.loc["2018-01-09", "open"]
    assert intra.decision_offsets(["08:00", "close", "close-60", "17:30"], o, 1440) == [30, 900, 1380, 1440]
    assert intra.session_of(T("2018-01-08 17:30"), cal.FOREX) == T("2018-01-09")
    assert intra.session_of(T("2018-01-09 17:00"), cal.FOREX) == T("2018-01-09")
    assert intra.session_of(T("2018-01-09 08:00"), cal.FOREX) == T("2018-01-09")
    # stocks are unaffected by the modulo: a time before the open is skipped
    assert intra.decision_offsets(["09:00", "10:00"], T("2018-01-09 09:30"), 390) == [30]


def test_forex_intraday_times_are_validated():
    def cls(times):
        return type("S", (BaseStrategy,), {"universe": ["EUR_USD"], "rebalance": "I", "lookback": 5,
                                           "decision_times": times, "bar": "1Min", "fields": ["close"]})
    assert intraday_interface_problems(cls(["03:00", "close", "close-30"])) == []
    assert "use \"close\"" in intraday_interface_problems(cls(["17:00"]))[0]
    assert "1..1439" in intraday_interface_problems(cls(["close-1440"]))[0]


def test_intraday_forex_backtest_earns_carry_overnight():
    base = synth_market(("EUR_USD",), start="2017-12-01", end="2018-02-28", seed=3, intraday=True)
    strat = make(["EUR_USD"], {"EUR_USD": 1.0}, "I", lookback=5, times=["close"])
    a = bt.run_backtest(strat, base, cost_bps=0.0)
    assert a.calendar == "forex" and a.returns.index[0] == T("2018-01-01")
    with_carry = make_market(base.prices, calendar=cal.FOREX, carry=pd.DataFrame({"EUR_USD": 0.26}, index=base.prices.index))
    with_carry.intraday = base.intraday
    b = bt.run_backtest(strat, with_carry, cost_bps=0.0)
    # same prices; each session also earns 0.26 / 260 = 0.1% on the position (multiplied by the day's growth)
    ratio = (1 + b.returns) / (1 + a.returns)
    assert ratio.iloc[3:].to_numpy() == pytest.approx(1.001, abs=2e-5)


def bi5(rows) -> bytes:
    raw = b"".join(struct.pack(">iiiiif", *r) for r in rows)
    return lzma.compress(raw)


def test_dukascopy_day_files_are_parsed_to_new_york_bar_ends():
    day = T("2018-01-09")
    df = dukascopy.parse_day(bi5([(0, 120000, 120010, 119990, 120020, 1.5),
                                  (60, 120010, 120010, 120010, 120010, 0.0)]), "EUR_USD", day)
    assert len(df) == 1                                                      # zero-volume minute dropped
    assert df.index[0] == T("2018-01-08 19:01")                              # 00:00-00:01 UTC ends 19:01 New York
    assert df.iloc[0]["open"] == pytest.approx(1.2) and df.iloc[0]["high"] == pytest.approx(1.2002)
    jpy = dukascopy.parse_day(bi5([(0, 112650, 112660, 112640, 112670, 2.0)]), "USD_JPY", day)
    assert jpy.iloc[0]["close"] == pytest.approx(112.66)
    assert dukascopy.parse_day(b"", "EUR_USD", day).empty
    assert dukascopy.day_url("EUR_USD", day).endswith("/EURUSD/2018/00/09/BID_candles_min_1.bi5")


def test_only_complete_forex_sessions_are_used(monkeypatch):
    monkeypatch.setattr(config, "FOREX_INTRADAY_DATA_START", "2018-01-08")
    calls = []

    def fetch(url):
        calls.append(url)
        y, m, d = (int(x) for x in url.split("/")[-4:-1])
        rows = [(k * 60, 120000 + k, 120000 + k, 120000 + k, 120000 + k, 1.0) for k in range(0, 1440, 60)]
        return bi5(rows)

    def load(now, end):
        monkeypatch.setattr(dukascopy, "last_full_day", lambda now_utc=None, real=last_full_day: real(T(now)))
        assert download.minutes(config.CACHE_DIR, "forex", ["EUR_USD"], T(end), fetch) == []
        return intra.load(["EUR_USD"], T(end), calendar="forex")

    last_full_day = dukascopy.last_full_day
    # now: Tuesday 2018-01-09 03:00 UTC -> UTC days through Monday the 8th are over
    out = load("2018-01-09 03:00", "2018-01-10")
    assert len(calls) == 2                                                   # Sunday 7th and Monday 8th
    minutes = out.raw["EUR_USD"].index
    assert minutes.min() > T("2018-01-07 17:00") and minutes.max() <= T("2018-01-08 17:00")     # Monday's session
    assert store.minute_state(config.CACHE_DIR, "forex") == {"EUR_USD": T("2018-01-08")}
    out = load("2018-01-11 03:00", "2018-01-10")
    assert len(calls) == 4                                                   # only the two new days
    assert T("2018-01-09 17:00") < out.raw["EUR_USD"].index.max() <= T("2018-01-10 17:00")


def _day_of(url: str) -> pd.Timestamp:
    y, m, d = (int(x) for x in url.split("/")[-4:-1])
    return pd.Timestamp(y, m + 1, d)


def _hourly(url: str) -> bytes:
    return bi5([(k * 60, 120000 + k, 120000 + k, 120000 + k, 120000 + k, 1.0) for k in range(0, 1440, 60)])


def test_a_weekday_dukascopy_says_it_does_not_have_is_asked_for_again(monkeypatch):
    """A busy Dukascopy answers "not found" for days it does have (2026-12-25)."""
    monkeypatch.setattr(config, "FOREX_INTRADAY_DATA_START", "2018-01-02")
    lost = T("2018-02-14")
    problems = download.minutes(config.CACHE_DIR, "forex", ["EUR_USD"], T("2018-03-30"),
                                lambda url: b"" if _day_of(url) == lost else _hourly(url))
    assert problems == ["EUR_USD: no minute bars yet for 2018-02-14"]
    assert store.minute_state(config.CACHE_DIR, "forex") == {"EUR_USD": T("2018-02-13")}
    assert download.minutes(config.CACHE_DIR, "forex", ["EUR_USD"], T("2018-03-30"), _hourly) == []
    bars = store.read_minutes(config.CACHE_DIR, "forex", "EUR_USD")
    assert len(bars.loc["2018-02-13 19:01":"2018-02-14 19:00"]) == 24        # the lost UTC day, once


def test_new_year_and_christmas_may_be_empty(monkeypatch):
    monkeypatch.setattr(config, "FOREX_INTRADAY_DATA_START", "2018-12-20")
    shut = {T("2018-12-25"), T("2019-01-01")}
    assert download.minutes(config.CACHE_DIR, "forex", ["EUR_USD"], T("2019-01-10"),
                            lambda url: b"" if _day_of(url) in shut else _hourly(url)) == []


def test_a_failed_pair_is_not_asked_for_month_after_month(monkeypatch):
    """Dukascopy refusing requests hung a pipeline run for hours (2026-12-25)."""
    monkeypatch.setattr(config, "FOREX_INTRADAY_DATA_START", "2018-01-02")
    asked = []

    def fetch(url):
        asked.append(url)
        if "EURUSD" in url and _day_of(url) >= T("2018-02-01"):
            raise dukascopy.DukascopyError("refused")
        return _hourly(url)

    problems = download.minutes(config.CACHE_DIR, "forex", ["EUR_USD", "GBP_USD"], T("2018-06-29"), fetch)
    assert problems == ["EUR_USD: refused"]                                  # once, not once a month
    assert sum("EURUSD" in u and _day_of(u) >= T("2018-02-01") for u in asked) == 1
    state = store.minute_state(config.CACHE_DIR, "forex")                    # January stays; the other pair goes on
    assert state == {"EUR_USD": T("2018-01-31"), "GBP_USD": T("2018-06-29")}


def test_a_minute_download_stops_at_its_time_budget_and_goes_on_later(monkeypatch):
    monkeypatch.setattr(config, "FOREX_INTRADAY_DATA_START", "2018-01-02")
    monkeypatch.setattr(download, "MINUTES_BUDGET", 30.0)
    clock, asked = [0.0], []
    monkeypatch.setattr(download, "time", SimpleNamespace(monotonic=lambda: clock[0]))

    def slow(url):                                                           # one minute per day file
        asked.append(url)
        clock[0] += 60
        return _hourly(url)

    pairs, end = ["EUR_USD", "GBP_USD"], T("2018-03-30")
    problems = download.minutes(config.CACHE_DIR, "forex", pairs, end, slow)
    assert len(asked) == download.MINUTES_BUDGET
    assert len(problems) == 2 and all("stopped after 30 minutes" in p for p in problems)
    assert store.minute_state(config.CACHE_DIR, "forex") == {"EUR_USD": T("2018-01-31")}
    assert download.minutes(config.CACHE_DIR, "forex", pairs, end, _hourly) == []
    assert store.minute_state(config.CACHE_DIR, "forex") == {p: end for p in pairs}


def test_new_days_come_before_missing_history(monkeypatch):
    """A long history a paper asks for never keeps the library's own tickers from their new day."""
    monkeypatch.setattr(config, "FOREX_INTRADAY_DATA_START", "2018-01-02")
    root = config.CACHE_DIR / "vault"
    download.minutes(root, "forex", ["USD_JPY"], T("2018-03-07"), _hourly, by_day=True)
    asked = []

    def fetch(url):
        asked.append(url)
        return _hourly(url)

    assert download.minutes(root, "forex", ["EUR_USD", "USD_JPY"], T("2018-03-08"), fetch, by_day=True) == []
    assert "USDJPY" in asked[0] and _day_of(asked[0]) == T("2018-03-08") and "EURUSD" in asked[1]
    assert store.minute_state(root, "forex") == {p: T("2018-03-08") for p in ("EUR_USD", "USD_JPY")}


def test_fx_strategies_in_the_library_validate_on_synthetic_data():
    mkt = synth_market(("EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD",
                        "USD_NOK", "USD_SEK"), start="2015-01-01", end="2019-06-28", seed=5)
    for sid in ("fx-dollar-basket", "fx-carry-lustig-2011"):
        entry = next(e for e in discover() if e.id == sid)
        report_, cls = validate(entry, mkt)
        assert report_["passed"], (sid, report_)


def test_when_fred_is_down_the_stored_rates_stay_in_use(monkeypatch):
    """FRED hanging cost 50 pipeline validations 30 minutes each (2026-12-18..20): ask once, use what is stored."""
    root, calls = config.CACHE_DIR, []
    days = pd.to_datetime(["2020-01-01", "2020-01-02"])
    store.write_csv(root / forex.ECB_FILE, pd.DataFrame({c: [1.0, 1.1] for c in config.FOREX_CURRENCIES}, index=days))
    store.write_csv(root / forex.RATES_FILE, pd.DataFrame({c: [1.0, 1.1] for c in config.FOREX_RATE_SERIES}, index=days))

    def down(url, *a, **k):
        calls.append(url)
        raise web.WebError("hanging")

    monkeypatch.setattr(web, "get", down)
    monkeypatch.setattr(data, "_ASKED", set())
    assert len(data.daily_closes("EUR_USD", T("2020-01-10"))) == 2
    assert len(calls) == 2                                     # the ECB and the first FRED series, once each
    data.ensure_forex(T("2020-01-10"))
    assert len(calls) == 2 and set(forex.load_rates()[0]) == set(config.FOREX_RATE_SERIES)
