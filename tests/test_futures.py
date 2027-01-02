"""Futures: tickers, the futures calendar, continuous contracts, roll costs and loading from a vault folder.

Offline: a tiny synthetic data vault is written to tmp_path in the vault's file layout.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import calendar as cal
from engine import config, costs, futures, store
from engine.data import load_market, make_market
from engine.interface import BaseStrategy
from engine.validate import check_data_coverage, check_interface
from helpers import synth_prices, valid_meta, write_rates


@pytest.fixture(autouse=True)
def interest_rates():
    """The cash rate every real market needs, in the (test's own) data vault."""
    root = config.VAULT_DIR / "data"
    write_rates(root)
    store.write_json(root / "status.json", {})


# --------------------------------------------------------------------------- #
# tickers and calendar
# --------------------------------------------------------------------------- #
def test_parse_ticker():
    assert futures.parse_ticker("ES=F") == ("ES", 1)
    assert futures.parse_ticker("ES2=F") == ("ES", 2)
    assert futures.parse_ticker("SR3=F") == ("SR3", 1)       # a root ending in a digit
    assert futures.parse_ticker("SR32=F") == ("SR3", 2)
    assert futures.parse_ticker("6E3=F") == ("6E", 3)
    for bad in ("BTC=F", "ES4=F", "ES", "XX2=F"):
        with pytest.raises(futures.FuturesError):
            futures.parse_ticker(bad)


def test_futures_calendar():
    assert cal.is_future("CL=F") and not cal.is_future("=F") and not cal.is_future("EURUSD=X")
    assert cal.calendar_of(["ES=F", "ZN2=F"]) == cal.FUTURES
    with pytest.raises(ValueError, match="mixes"):
        cal.calendar_of(["ES=F", "SPY"])
    # futures sessions are NYSE sessions
    assert cal.sessions("2024-01-01", "2024-01-31", cal.FUTURES).equals(cal.sessions("2024-01-01", "2024-01-31"))
    spec = config.CALENDARS[cal.FUTURES]
    assert spec["borrow_spread_bps"] == spec["short_borrow_bps"] == 0 and not spec["needs_cash"] and not spec["credit_carry"]


# --------------------------------------------------------------------------- #
# continuous contracts
# --------------------------------------------------------------------------- #
def _two_contracts() -> pd.DataFrame:
    """Contract A (2024-03) and B (2024-06) over 10 sessions; B's open interest passes A's on day 5."""
    days = cal.sessions("2024-03-01", "2024-03-14")[:10]
    pa = 100.0 * np.cumprod(np.r_[1.0, np.full(9, 1.01)])     # A rises 1% a day
    pb = 102.0 * np.cumprod(np.r_[1.0, np.full(9, 0.99)])     # B falls 1% a day
    oia = [100, 100, 100, 100, 100, 40, 30, 20, 10, 5]
    oib = [10, 20, 30, 40, 50, 90, 95, 99, 99, 99]
    rows = []
    for k, d in enumerate(days):
        rows.append((d, "2024-03", pa[k], oia[k], 1.0))
        rows.append((d, "2024-06", pb[k], oib[k], 1.0))
    return pd.DataFrame(rows, columns=["date", "expiry", "price", "oi", "volume"])


def test_roll_follows_open_interest_one_session_late():
    c = futures.build(_two_contracts(), "XX", ranks=2)
    held = c.held[1].tolist()
    # B's open interest of day 5 (row 5) is known only on day 6 (row 6): the roll happens at row 6's close
    assert held == ["2024-03"] * 6 + ["2024-06"] * 4
    assert c.rolled[1].tolist() == [False] * 6 + [True] + [False] * 3
    # contract 2 is the next month after contract 1
    assert c.held[2].iloc[0] == "2024-06" and pd.isna(c.held[2].iloc[-1])


def test_adjusted_prices_chain_the_held_contracts_returns():
    c = futures.build(_two_contracts(), "XX", ranks=1)
    r = c.adjusted[1].pct_change().iloc[1:].to_numpy()
    # rows 1..6 earn A's +1% (A is held through row 6's close), rows 7..9 earn B's -1%
    assert np.allclose(r[:6], 0.01) and np.allclose(r[6:], -0.01)
    # the last adjusted price is the real price of the contract held
    last_b = 102.0 * 0.99 ** 9
    assert math.isclose(c.adjusted[1].iloc[-1], last_b)


def test_carry_is_annualised_roll_yield():
    df = _two_contracts()
    c = futures.build(df, "XX", ranks=1)
    first = df[df["date"] == df["date"].iloc[0]].set_index("expiry")["price"]
    expect = (math.log(first["2024-03"]) - math.log(first["2024-06"])) / (3 / 12)
    assert math.isclose(c.carry[1].iloc[0], expect)
    assert np.isnan(c.carry[1].iloc[-1])      # B has no later month: unknown


def test_roll_candidates_stay_near_the_front():
    """A far contract with the most open interest is not picked (only the nearest few compete)."""
    days = cal.sessions("2024-03-01", "2024-03-08")[:5]
    exp = ["2024-03", "2024-06", "2024-09", "2024-12", "2025-03", "2025-06"]
    oi = [500, 400, 300, 200, 100, 999]
    rows = [(d, e, 100.0, o, 1.0) for d in days for e, o in zip(exp, oi)]
    c = futures.build(pd.DataFrame(rows, columns=["date", "expiry", "price", "oi", "volume"]), "XX", ranks=1)
    assert set(c.held[1]) == {"2024-03"}


def test_thin_serial_months_neither_compete_nor_cause_a_roll_back():
    """Thin monthly contracts (no real open interest) between the active months are skipped,
    and the contract held is kept while it trades, even when serial months crowd in."""
    days = cal.sessions("2024-03-01", "2024-03-14")[:6]
    exp = ["2024-03", "2024-04", "2024-05", "2024-06", "2024-07"]
    oi_by_day = [[100, 2, 1, 1, 90], [80, 2, 1, 1, 95], [60, 2, 1, 1, 99],    # Jul passes Mar on day 1
                 [50, 2, 1, 1, 99], [40, 2, 1, 1, 99], [30, 2, 1, 1, 99]]
    rows = [(d, e, 100.0, o, 1.0) for d, ois in zip(days, oi_by_day) for e, o in zip(exp, ois)]
    c = futures.build(pd.DataFrame(rows, columns=["date", "expiry", "price", "oi", "volume"]), "XX", ranks=1)
    assert c.held[1].tolist() == ["2024-03", "2024-03", "2024-07", "2024-07", "2024-07", "2024-07"]
    assert int(c.rolled[1].sum()) == 1


# --------------------------------------------------------------------------- #
# a vault folder on disk -> load_market
# --------------------------------------------------------------------------- #
def _write_vault(root, sessions: pd.DatetimeIndex) -> None:
    """ES with quarterly contracts: settlements and open interest (statistics) and bars (ohlcv-1d)."""
    rng = np.random.default_rng(3)
    stats, bars = [], []
    months = pd.period_range(sessions[0].to_period("Q").asfreq("M", "end"), periods=120, freq="M")[::3]
    level = 2000.0
    for d in sessions:
        level *= 1 + rng.normal(0.0003, 0.01)
        live = [m for m in months if d.to_period("M") <= m][:3]
        for k, m in enumerate(live):
            px = level * (1 + 0.002 * k)
            months_left = (m - d.to_period("M")).n
            oi = 1000 * (k + 1) if months_left < 1 else 1000 * (3 - k)
            sym = f"ES{'FGHJKMNQUVXZ'[m.month - 1]}{m.year % 10}"
            stats.append((f"{d:%Y-%m-%d}", sym, f"{m.year}-{m.month:02d}", px, 1, oi, 500))
            bars.append((f"{d:%Y-%m-%d}", sym, f"{m.year}-{m.month:02d}", px, px, px, px * 0.999, 500))
    for schema, rows, cols in (
            ("statistics", stats, ["date", "symbol", "expiry", "settle", "settle_final", "open_interest",
                                   "cleared_volume"]),
            ("ohlcv-1d", bars, ["date", "symbol", "expiry", "open", "high", "low", "close", "volume"])):
        df = pd.DataFrame(rows, columns=cols)
        for year, part in df.groupby(df["date"].str[:4]):
            path = root / schema / "ES" / f"{year}.csv"
            path.parent.mkdir(parents=True, exist_ok=True)
            part.to_csv(path, index=False)


@pytest.fixture
def vault(tmp_path, monkeypatch):
    sessions = cal.sessions("2014-10-01", "2019-06-28")
    _write_vault(tmp_path, sessions)
    monkeypatch.setattr(config, "FUTURES_DATA_DIR", tmp_path)
    futures.clear_cache()
    yield tmp_path
    futures.clear_cache()


def test_load_market_reads_the_vault(vault):
    m = load_market(["ES=F", "ES2=F"], now_utc=pd.Timestamp("2019-07-01 23:00", tz="UTC"), with_factors=False)
    fm = m.futures
    assert fm is not None and fm.calendar == cal.FUTURES
    assert list(fm.prices.columns) == ["ES2=F", "ES=F"]
    assert fm.end == pd.Timestamp("2019-06-28")
    # settlements are used (the bars' closes are 0.1% lower)
    held = futures.held_frame(["ES=F"], fm.prices.index)["ES=F"]
    assert held.iloc[-1] in ("2019-06", "2019-09")
    assert fm.rolls["ES=F"].sum() > 10            # quarterly rolls over ~4.7 years
    assert fm.carry["ES=F"].notna().all()
    assert m.for_universe(["ES=F"]) is fm
    assert not config.CACHE_DIR.exists()          # licensed data is never copied into data/cache


def test_a_new_day_leaves_the_old_rows_of_the_base_untouched(vault):
    """The base tells whether old data changed (library.MarketHasher), so it must match to the last bit. Compared
    by rounded returns, a futures price moving in ticks (2048.00 -> 2049.00 is 0.00048828125) sat on the edge
    of the rounding, and most futures strategies were rerun from 2018 every day until 2026-12-25."""
    load = lambda day: load_market(["ES=F", "ES2=F"], now_utc=pd.Timestamp(f"{day} 23:00", tz="UTC"),  # noqa: E731
                                   with_factors=False).futures
    long = load("2019-06-28")
    for f in vault.glob("*/ES/2019.csv"):
        rows = pd.read_csv(f)
        rows[rows["date"] <= "2019-06-14"].to_csv(f, index=False)
    futures.clear_cache()
    short = load("2019-06-28")
    assert short.end == pd.Timestamp("2019-06-14") and long.end == pd.Timestamp("2019-06-28")
    assert (long.base.loc[:short.end] == short.base).all().all()
    assert not (long.prices.loc[:short.end] == short.prices).all().all()          # the prices are rescaled
    pd.testing.assert_frame_equal(long.base.pct_change(), long.prices.pct_change(), rtol=1e-9, atol=1e-12)


def test_missing_vault_fails_data_coverage(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "FUTURES_DATA_DIR", tmp_path / "nowhere")
    futures.clear_cache()
    m = load_market(["ES=F"], now_utc=pd.Timestamp("2019-07-01 23:00", tz="UTC"), with_factors=False)

    class S(BaseStrategy):
        universe = ["ES=F"]
        rebalance = "M"
        lookback = 5

        def weights(self, prices, ctx):
            return {"ES=F": 1.0}

    res = check_data_coverage(S, m.futures)
    assert not res["passed"] and "private data vault" in res["detail"]
    futures.clear_cache()


def test_a_lagging_vault_ends_the_futures_market_and_the_ledger_waits(tmp_path, monkeypatch):
    """The vault's top-up is off: futures run through its last date, and a strategy registered
    meanwhile is credited only with sessions after its real registration date, once data arrives."""
    from engine import ledger

    vault_dir, ledger_dir = tmp_path / "vault", tmp_path / "ledger"
    monkeypatch.setattr(config, "FUTURES_DATA_DIR", vault_dir)
    _write_vault(vault_dir, cal.sessions("2014-10-01", "2019-06-28"))
    futures.clear_cache()

    class Long(BaseStrategy):
        universe = ["ES=F"]
        rebalance = "M"
        lookback = 5

        def weights(self, prices, ctx):
            return {"ES=F": 1.0}

    def market(now: str):
        futures.clear_cache()
        return load_market(["ES=F"], now_utc=pd.Timestamp(now, tz="UTC"), with_factors=False).futures

    m = market("2019-08-15 23:00")                     # six weeks later, still no new data
    assert m.end == pd.Timestamp("2019-06-28") and m.clock_end == pd.Timestamp("2019-08-15")
    assert check_data_coverage(Long, m)["passed"]      # not a dead market
    registry = {}
    n, note = ledger.track_strategy(registry, "fut-x", "h1", Long(), m, bt.run_backtest(Long(), m), ledger_dir)
    assert n == 0 and registry["fut-x"]["live_start"] == "2019-08-15" and "2019-06-28" in note
    m = market("2019-08-20 23:00")                     # the code changes while the data still lags
    ledger.track_strategy(registry, "fut-x", "h2", Long(), m, bt.run_backtest(Long(), m), ledger_dir)
    assert registry["fut-x"]["versions"][1]["from"] == "2019-08-21"

    _write_vault(vault_dir, cal.sessions("2014-10-01", "2019-09-30"))   # the top-up fills the gap
    m = market("2019-10-01 23:00")
    assert m.end == pd.Timestamp("2019-09-30")
    n, _ = ledger.track_strategy(registry, "fut-x", "h2", Long(), m, bt.run_backtest(Long(), m), ledger_dir)
    rows = ledger.read_rows(ledger_dir, "fut-x")
    assert n == len(rows) > 0
    assert rows.index.min() == pd.Timestamp("2019-08-16") and rows.index.max() == pd.Timestamp("2019-09-30")
    assert set(rows.loc[:"2019-08-20", "version"]) == {1} and set(rows.loc["2019-08-21":, "version"]) == {2}
    futures.clear_cache()


# --------------------------------------------------------------------------- #
# backtest accounting
# --------------------------------------------------------------------------- #
class HoldBoth(BaseStrategy):
    universe = ["ES=F", "CL=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices, ctx):
        return {"ES=F": 1.0, "CL=F": -0.5}


def _futures_market(rolls_on=None, carry=None):
    px = synth_prices(("ES=F", "CL=F"), "2017-06-01", "2018-12-31", daily_returns={"ES=F": 0.001, "CL=F": -0.001},
                      calendar=cal.FUTURES)
    rolls = pd.DataFrame(False, index=px.index, columns=px.columns)
    for d in rolls_on or []:
        rolls.loc[pd.Timestamp(d), "ES=F"] = True
    return make_market(px, calendar=cal.FUTURES, rolls=rolls, carry=carry)


def test_a_roll_trades_the_position_twice():
    plain = bt.run_backtest(HoldBoth(), _futures_market())
    rolled = bt.run_backtest(HoldBoth(), _futures_market(["2018-03-15", "2018-06-15"]))
    extra = rolled.costs - plain.costs
    cost = costs.of(_futures_market(), ["ES=F"]).trade[0]
    for d in ("2018-03-15", "2018-06-15"):
        w = plain.holdings.loc[d, "ES=F"]
        assert math.isclose(extra.loc[d], 2 * cost * abs(w) * (1 + plain.gross.loc[d]), rel_tol=1e-6)
    assert math.isclose(extra.sum(), extra.loc["2018-03-15"] + extra.loc["2018-06-15"])
    assert rolled.trades.loc["2018-03-15"] > plain.trades.loc["2018-03-15"]


def test_futures_need_no_cash_and_carry_is_not_credited():
    px_idx = cal.sessions("2017-06-01", "2018-12-31", cal.FUTURES)
    carry = pd.DataFrame({"ES=F": 0.5, "CL=F": 0.5}, index=px_idx)     # 50% a year: would be visible
    res = bt.run_backtest(HoldBoth(), _futures_market(carry=carry))
    base = bt.run_backtest(HoldBoth(), _futures_market())
    assert np.allclose(res.returns, base.returns)
    # leverage (weights 1.0 and -0.5, cash 0.5) and a short pay no borrow rate: gross = price returns only
    h = base.holdings.shift(1).iloc[1:]
    r = _futures_market().prices.pct_change().loc[h.index]
    assert np.allclose(base.gross.iloc[1:], (h * r[h.columns]).sum(axis=1))


def test_ctx_carry_reaches_the_strategy():
    seen = {}

    class Peek(BaseStrategy):
        universe = ["ES=F", "CL=F"]
        rebalance = "M"
        lookback = 5

        def weights(self, prices, ctx):
            seen.update(ctx.carry)
            return {}

    idx = cal.sessions("2017-06-01", "2018-12-31", cal.FUTURES)
    carry = pd.DataFrame({"ES=F": 0.02, "CL=F": np.nan}, index=idx)
    bt.run_backtest(Peek(), _futures_market(carry=carry))
    assert seen == {"ES=F": 0.02}                 # unknown carry is left out, not NaN


def test_validation_rejects_intraday_and_unknown_markets():
    class Intraday(BaseStrategy):
        universe = ["ES=F"]
        rebalance = "I"
        lookback = 5
        decision_times = ["close"]

        def weights(self, prices, ctx):
            return {}

    class Unknown(BaseStrategy):
        universe = ["VX=F"]
        rebalance = "M"
        lookback = 5

        def weights(self, prices, ctx):
            return {}

    a = check_interface(Intraday, valid_meta("x", ["ES=F"], rebalance="I"))
    b = check_interface(Unknown, valid_meta("y", ["VX=F"]))
    assert not a["passed"] and "daily only" in a["detail"]
    assert not b["passed"] and "not a supported futures market" in b["detail"]


def test_the_bar_close_fills_only_long_holes_in_the_settlements():
    """A holiday between two settlements gets no price; a stretch CME's statistics miss gets the bars' closes."""
    day = lambda *d: np.array(d, dtype="datetime64[D]").astype("int64")
    known = day("2026-01-02", "2026-01-06", "2026-03-02")
    asked = day("2026-01-05", "2026-02-02", "2026-03-10", "2025-12-01")
    # a holiday; inside the two-month hole; after the last settlement; before the first
    assert futures._in_short_hole(asked, known).tolist()[:3] == [True, False, False]


def test_a_strategy_sees_the_roll_yield_of_every_session_up_to_the_decision():
    idx = _futures_market().prices.index
    carry = pd.DataFrame({"ES=F": np.arange(len(idx)) / 1e4, "CL=F": 0.5}, index=idx)
    market = _futures_market(carry=carry)
    day = idx[300]
    ctx = bt.context_for(market, day, ["ES=F"])
    assert list(ctx.carry_history) == ["ES=F"] and ctx.carry_history.index[-1] == day
    assert ctx.carry_history["ES=F"].iloc[-1] == ctx.carry["ES=F"] == carry["ES=F"].iloc[300]
    ctx.carry_history.iloc[:] = 9.0                                   # a copy: the market keeps its own
    assert market.carry["ES=F"].iloc[0] == 0.0


def test_daily_bars_are_those_of_the_contract_held(vault):
    m = load_market(["ES=F"], now_utc=pd.Timestamp("2019-07-01 23:00", tz="UTC"), with_factors=False).futures
    rows = m.bars.rows("ES=F")
    assert (rows["high"] >= 1).all() and (rows["low"] <= 1).all() and rows.index[-1] == m.end
    day = m.prices.index[-1]
    table = m.bars.window(["high", "volume"], m.prices, ["ES=F"], len(m.prices) - 1, 5)
    assert table["high"].index[-1] == day and (table["high"] >= m.prices.tail(5)).all().all()
    assert (table["volume"] > 0).all().all()
