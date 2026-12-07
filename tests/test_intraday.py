"""Intraday strategies (rebalance "I"): bars, execution timing, costs, no look-ahead, ledger, validation, Alpaca parsing."""
import json

import numpy as np
import pandas as pd
import pytest

from engine import alpaca, config, ledger
from engine import backtest as bt
from engine import intraday as intra
from engine.data import make_market
from engine.interface import BaseStrategy
from engine.validate import validate_folder
from helpers import strategy_code, synth_market, synth_minutes, valid_meta, write_strategy

T = pd.Timestamp
COST = 10.0


@pytest.fixture(scope="module")
def mkt():
    return synth_market(tickers=("A", "B"), start="2017-09-01", end="2018-03-29", seed=4, intraday=True)


def price_at(mkt, ticker, ts):
    """Price at a time: the session's open at 09:30, else the close of the minute ending then."""
    data = mkt.intraday
    raw = data.raw[ticker]
    if ts.hour == 9 and ts.minute == 30:
        return float(raw["open"].loc[ts + pd.Timedelta(minutes=1)])
    return float(raw["close"].loc[ts])


def make(times, rule, bar="1Min", lookback=5, fields=("close",), universe=("A", "B")):
    class S(BaseStrategy):
        pass
    S.universe, S.rebalance, S.lookback = list(universe), "I", lookback
    S.decision_times, S.bar, S.fields = list(times), bar, list(fields)
    S.weights = lambda self, prices, ctx: rule(prices, ctx)
    return S()


def test_bars_have_the_right_ends_and_values(mkt):
    data = mkt.intraday
    bars = data.bars(["A"], "30Min", ["open", "high", "low", "close", "volume"])
    day = bars.loc["2018-01-03"]
    assert list(day.index[:2]) == [T("2018-01-03 10:00"), T("2018-01-03 10:30")] and day.index[-1] == T("2018-01-03 16:00")
    raw = data.raw["A"].loc["2018-01-03 09:31":"2018-01-03 10:00"]
    first = day.iloc[0]
    assert first[("open", "A")] == raw["open"].iloc[0] and first[("close", "A")] == raw["close"].iloc[-1]
    assert first[("high", "A")] == raw["high"].max() and first[("low", "A")] == raw["low"].min()
    assert first[("volume", "A")] == raw["volume"].sum()
    daily = data.bars(["A"], "1Day", ["close"])
    assert daily.loc["2018-01-03"].index[0] == T("2018-01-03 16:00")
    assert daily.loc[T("2018-01-03 16:00"), "A"] == mkt.prices.loc["2018-01-03", "A"]


def test_round_trip_inside_the_day_is_hand_computed(mkt):
    # Buy A at the 10:00 decision (fills 10:01), sell at the 15:59 decision (fills at the 16:00 close).
    s = make(["10:00", "15:59"], lambda p, ctx: {"A": 1.0} if ctx.time.hour == 10 else {})
    res = bt.run_backtest(s, mkt, cost_bps=COST)
    d = T("2018-01-03")
    ratio = price_at(mkt, "A", T("2018-01-03 16:00")) / price_at(mkt, "A", T("2018-01-03 10:01"))
    c = COST / 1e4
    nav = (1 - c) * ratio * (1 - c)
    assert res.returns.loc[d] == pytest.approx(nav - 1, abs=1e-12)
    assert res.costs.loc[d] == pytest.approx(c + c * (1 - c) * ratio, abs=1e-12)
    assert res.trades.loc[d] == pytest.approx(2.0)
    assert (res.holdings.abs().sum(axis=1) == 0).all()      # flat at every close


def test_overnight_hold_trades_at_the_close_then_the_next_open(mkt):
    # Buy at 15:59 (fills at the close), sell at the "close" decision (fills at the next open).
    s = make(["15:59", "close"], lambda p, ctx: {} if ctx.is_close else {"A": 1.0})
    res = bt.run_backtest(s, mkt, cost_bps=0.0)
    d0, d1 = T("2018-01-03"), T("2018-01-04")
    overnight = price_at(mkt, "A", T("2018-01-04 09:30")) / price_at(mkt, "A", T("2018-01-03 16:00")) - 1
    assert res.returns.loc[d1] == pytest.approx(overnight, abs=1e-12)
    assert res.holdings.loc[d0, "A"] == pytest.approx(1.0)
    assert res.returns.index[0] == T("2018-01-02")           # nothing before OOS_START


def test_strategy_never_sees_the_future(mkt):
    seen = []

    def rule(prices, ctx):
        seen.append((ctx.time, prices.index[-1], float(prices["A"].iloc[-1])))
        return {}

    bt.run_backtest(make(["10:00", "12:30", "close"], rule, bar="30Min", lookback=20), mkt)
    assert seen and all(last == t for t, last, _ in seen)
    t, _, px = seen[5]
    assert px == price_at(mkt, "A", t)


def test_close_minus_fires_on_early_close_days():
    m = synth_market(tickers=("A",), start="2017-09-01", end="2018-12-31", seed=1, intraday=True)
    s = make(["10:00", "close-1", "15:59"], lambda p, ctx: {"A": 1.0} if ctx.time.hour == 10 else {},
             universe=("A",))
    res = bt.run_backtest(s, m, cost_bps=0.0)
    early = T("2018-11-23")                                   # 13:00 close
    assert res.holdings.loc[early, "A"] == 0.0               # "close-1" sold at 12:59 -> 13:00
    assert (res.holdings["A"] == 0).all()


def test_entry_time_and_price_are_reported(mkt):
    log = []

    def rule(prices, ctx):
        log.append(ctx)
        if "A" in ctx.holdings:
            return None
        return {"A": 0.5} if ctx.time.hour == 11 else None

    bt.run_backtest(make(["11:00", "14:00"], rule, bar="60Min" if False else "30Min", lookback=4), mkt)
    held = [c for c in log if "A" in c.holdings]
    assert held
    first = held[0]
    entered = first.entry_date["A"]
    assert entered.hour == 11 and entered.minute == 1          # filled one minute after the decision
    assert first.entry_price["A"] == pytest.approx(price_at(mkt, "A", entered))


class Swing(BaseStrategy):
    """Buys after a down half hour, exits on a 1% loss from entry or after 20 bars (overnight holds)."""
    universe, rebalance, lookback = ["A", "B"], "I", 30
    decision_times, bar, fields = ["10:00", "13:00", "close"], "30Min", ["close"]

    def weights(self, prices, ctx):
        a = prices["A"]
        if "A" in ctx.holdings:
            loss = a.iloc[-1] / ctx.entry_price["A"] - 1
            return {"A": 0.0} if loss < -0.01 or ctx.sessions_held("A", prices) >= 20 else None
        if not ctx.is_close and a.iloc[-1] < a.iloc[-2]:
            return {"A": 0.8, "B": -0.2}
        return None


def test_live_ledger_matches_the_backtest(tmp_path, mkt):
    full = bt.run_backtest(Swing(), mkt, cost_bps=5.0)
    d = full.returns.index
    reg = {}

    def track(end):
        idx = mkt.prices.index[mkt.prices.index <= end]
        sessions = mkt.intraday.sessions.loc[:end]
        raw = {t: f[f.index.normalize() <= end] for t, f in mkt.intraday.raw.items()}
        m = make_market(mkt.prices.loc[idx], mkt.rf.loc[idx], None, intra.IntradayData.from_minutes(raw, sessions))
        return ledger.track_strategy(reg, "s", "h", Swing(), m, 5.0, bt.run_backtest(Swing(), m, 5.0), tmp_path)

    track(d[5])
    for k in range(6, 45):
        track(d[k])
    rows = ledger.read_rows(tmp_path, "s")
    assert list(rows.index) == list(d[6:45])
    assert rows["ret"].to_numpy() == pytest.approx(full.returns.iloc[6:45].to_numpy(), abs=1e-9)
    assert (rows["cost"] > 0).sum() >= 3
    assert reg["s"]["versions"][0]["settings"]["intraday_exec_lag_min"] == config.INTRADAY_EXEC_LAG_MIN


def test_validation_passes_and_checks_the_schedule(tmp_path):
    m = synth_market(tickers=("A", "B"), start="2017-06-01", end="2018-03-29", seed=2, intraday=True)
    extra = ('    decision_times = ["10:00", "close-30"]\n    bar = "30Min"\n')
    code = strategy_code(["A", "B"], "return {'A': 0.5} if ctx.time.hour == 10 else {}", rebalance="I", lookback=13)
    code = code.replace("    lookback = 13\n", "    lookback = 13\n" + extra)
    folder = write_strategy(tmp_path, "intra-x-2020", code, valid_meta("intra-x-2020", ["A", "B"], "I"))
    report = validate_folder(folder, m)
    assert report["passed"], report
    # several fields: (field, ticker) columns, weights still keyed by ticker
    multi = strategy_code(["A", "B"], "return {'A': 0.5} if prices['high']['A'].iloc[-1] > prices['low']['A'].iloc[-1] else {}",
                          rebalance="I", lookback=13)
    multi = multi.replace("    lookback = 13\n", "    lookback = 13\n" + extra + '    fields = ["high", "low", "close"]\n')
    folder = write_strategy(tmp_path, "intra-hl-2020", multi, valid_meta("intra-hl-2020", ["A", "B"], "I"))
    report = validate_folder(folder, m)
    assert report["passed"], report
    bad = code.replace('"close-30"', '"17:15"')
    folder = write_strategy(tmp_path, "intra-y-2020", bad, valid_meta("intra-y-2020", ["A", "B"], "I"))
    checks = {c["name"]: c for c in validate_folder(folder, m)["checks"]}
    assert not checks["interface"]["passed"] and "17:15" in checks["interface"]["detail"]


def test_window_holds_only_completed_bars(mkt):
    seen = []

    def rule(prices, ctx):
        seen.append((ctx.time, prices.index[-1]))
        return {}

    bt.run_backtest(make(["10:15", "close-1"], rule, bar="30Min", lookback=3), mkt)
    t, last = seen[3]
    assert last <= t and (t - last) < pd.Timedelta(minutes=30)
    assert any(t.minute == 59 and last.minute == 30 for t, last in seen)   # 15:59 sees the 15:30 bar


def test_without_minute_data_only_intraday_strategies_fail(tmp_path):
    m = synth_market(tickers=("A", "B"), start="2016-06-01", end="2018-03-29")   # no intraday data
    code = strategy_code(["A", "B"], "return {}", rebalance="I", lookback=5)
    code = code.replace("    lookback = 5\n", '    lookback = 5\n    decision_times = ["close"]\n')
    folder = write_strategy(tmp_path, "intra-z-2020", code, valid_meta("intra-z-2020", ["A", "B"], "I"))
    checks = {c["name"]: c for c in validate_folder(folder, m)["checks"]}
    assert not checks["data_coverage"]["passed"] and "APCA_API_KEY_ID" in checks["data_coverage"]["detail"]


# --------------------------------------------------------------------------- #
# Alpaca: parsing, regular hours, incremental cache, adjustments
# --------------------------------------------------------------------------- #
def bar(t_utc, px, v=100):
    return {"t": t_utc, "o": px, "h": px + 1, "l": px - 1, "c": px + 0.5, "v": v}


def test_minute_frame_uses_end_times_and_regular_hours():
    sessions = alpaca.session_times("2018-01-03", "2018-01-03")
    bars = [bar("2018-01-03T14:29:00Z", 1.0),     # 09:29 ET: pre-market, dropped
            bar("2018-01-03T14:30:00Z", 2.0),     # 09:30 ET -> ends 09:31
            bar("2018-01-03T20:59:00Z", 3.0),     # 15:59 ET -> ends 16:00
            bar("2018-01-03T21:00:00Z", 4.0)]     # 16:00 ET: after hours, dropped
    df = alpaca.minute_frame(bars, sessions)
    assert list(df.index) == [T("2018-01-03 09:31"), T("2018-01-03 16:00")]
    assert df["open"].tolist() == [2.0, 3.0]


def test_load_symbol_downloads_only_new_sessions_and_pages(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "INTRADAY_CACHE_DIR", tmp_path)
    monkeypatch.setattr(config, "INTRADAY_DATA_START", "2018-01-02")
    calls = []

    def fetch(path, params):
        calls.append(dict(params))
        if params["timeframe"] == "1Day":
            adj = {"raw": 1.0, "split": 0.5, "all": 0.45}[params["adjustment"]]
            days = pd.bdate_range(params["start"][:10], params["end"][:10])
            return {"bars": {"X": [{"t": f"{d:%Y-%m-%d}T05:00:00Z", "o": 1, "h": 1, "l": 1, "c": 100 * adj, "v": 1}
                                   for d in days if d.weekday() < 5]}}
        sess = alpaca.session_times(params["start"][:10], params["end"][:10])
        utc_opens = sess["open"].dt.tz_localize(alpaca.ET).dt.tz_convert("UTC")
        two = [bar((o + pd.Timedelta(minutes=k)).strftime("%Y-%m-%dT%H:%M:%SZ"), 100.0)
               for o in utc_opens for k in range(2)]
        if "page_token" not in params:
            return {"bars": {"X": two[:1]}, "next_page_token": "p2"}
        return {"bars": {"X": two[1:]}, "next_page_token": None}

    m1, d1 = alpaca.load_symbol("X", T("2018-01-03"), fetch)
    assert len(m1) == 4 and any("page_token" in c for c in calls)        # 2 sessions x 2 bars, 2 pages
    n_before = len(calls)
    m2, _ = alpaca.load_symbol("X", T("2018-01-03"), fetch)          # cached: no new request at all
    assert len(calls) == n_before and len(m2) == 4
    m3, _ = alpaca.load_symbol("X", T("2018-01-04"), fetch)          # one new session only
    minute_calls = [c for c in calls if c["timeframe"] == "1Min"]
    assert minute_calls[-1]["start"].startswith("2018-01-04")
    px, vol = alpaca.price_factors(d1, pd.DatetimeIndex([T("2018-01-02")]))
    assert px[0] == pytest.approx(0.45) and vol[0] == pytest.approx(0.5)
    without_keys, _ = alpaca.load_symbol("X", T("2018-01-04"), None)  # no keys: cache only
    assert len(without_keys) == len(m3)
    with pytest.raises(alpaca.AlpacaError, match="APCA_API_KEY_ID"):
        alpaca.load_symbol("NOPE", T("2018-01-04"), None)


def test_adjustment_factors_scale_prices_and_volume():
    data, _ = synth_minutes(("A",), "2018-01-02", "2018-01-05", seed=3)
    n = len(data.sessions)
    data.factors["A"] = (np.full(n, 0.5), np.full(n, 0.25))
    data._cache.clear()
    filled = data.filled("A")
    raw = data.raw["A"]
    assert filled["close"][0] == pytest.approx(raw["close"].iloc[0] * 0.5)
    assert filled["volume"][0] == pytest.approx(raw["volume"].iloc[0] / 0.25)
