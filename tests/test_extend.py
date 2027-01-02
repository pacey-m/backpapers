"""Extending a stored backtest by the new sessions gives exactly the full backtest (engine/backtest.py:
extend_backtest), and run_library extends only when the old data is unchanged (lib.MarketHasher.prefix)."""
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from engine import backtest as bt
from engine import config
from engine import library as lib
from engine.data import make_market
from engine.loader import discover, load_strategy_class
from helpers import strategy_code, synth_market, valid_meta, write_strategy

# An entry/exit rule that reads holdings, entry price and sessions held: the state a resume must carry.
EXIT_RULE = """
p = prices['A']
if ctx.holdings.get('A', 0.0):
    if p.iloc[-1] < ctx.entry_price['A'] * 0.98 or ctx.sessions_held('A', prices) >= 6:
        return {'A': 0.0}
    return None
return {'A': 0.8} if p.iloc[-1] > p.iloc[-4] else None
"""
MOMENTUM = "r = prices.iloc[-1] / prices.iloc[0] - 1\nreturn {t: (0.5 if r[t] > 0 else -0.3) for t in prices.columns}"
INDEX_TOP5 = ("r = (prices.iloc[-1] / prices.iloc[0] - 1).drop('SPY').dropna().sort_values()\n"
              "return {t: 0.2 for t in r.index[-5:]}")

CASES = [
    ("exit-a-2010", ["A"], EXIT_RULE, "D"),
    ("mom-b-2011", ["A", "B"], MOMENTUM, "W"),
    ("mom-c-2012", ["A", "B"], MOMENTUM, "M"),
    ("index-d-2013", ["SP500", "SPY"], INDEX_TOP5, "D"),
]


def market(end, revise=False):
    m = synth_market(("A", "B", "SPY", "SP500"), start="2016-06-01", end=end, seed=5)
    if revise:                                     # a dividend adjustment rewrites old prices
        px = m.prices.copy()
        px.loc[:"2018-06-01", "A"] *= 0.99
        m = make_market(px, 0.0, None, universes=m.universes)
    return m


@pytest.fixture(autouse=True)
def no_periodic_rerun(monkeypatch):
    """The tests jump a month ahead; the periodic full rerun (tested on its own) is kept out of the way."""
    monkeypatch.setattr(config, "EXTEND_FULL_DAYS", 1000)


@pytest.fixture
def library(tmp_path):
    sdir = tmp_path / "strategies"
    for sid, uni, body, reb in CASES:
        write_strategy(sdir, sid, strategy_code(uni, body, rebalance=reb), valid_meta(sid, uni, rebalance=reb))
    return discover(sdir)


def assert_same(a: bt.BacktestResult, b: bt.BacktestResult):
    for name in ("returns", "gross", "costs", "trades", "funding"):
        pd.testing.assert_series_equal(getattr(a, name), getattr(b, name), check_exact=True)
    pd.testing.assert_frame_equal(a.holdings, b.holdings, check_exact=True)
    assert a.decisions == b.decisions and a.state == b.state and a.start_note == b.start_note


@pytest.mark.parametrize("ends", [("2018-11-30", "2018-12-03"), ("2018-11-14", "2018-12-31")])
def test_an_extended_backtest_is_exactly_the_full_backtest(library, ends):
    """One new session or many, across week and month ends, entries and exits, index members."""
    short, long = market(ends[0]), market(ends[1])
    for e in library:
        cls = load_strategy_class(e)
        old = bt.run_backtest(cls(), short, cost_bps=10.0)
        assert old.state is not None and old.state["date"] == old.returns.index[-1 - config.RESUME_SESSIONS]
        extended = bt.extend_backtest(cls(), long, old, 10.0)
        assert extended is not None, e.id
        assert_same(extended, bt.run_backtest(cls(), long, cost_bps=10.0))
        cls.expanding = True                       # the same when it sees all past data
        old = bt.run_backtest(cls(), short, cost_bps=10.0)
        assert_same(bt.extend_backtest(cls(), long, old, 10.0), bt.run_backtest(cls(), long, cost_bps=10.0))


@pytest.mark.parametrize("ticker", ["BTC-USD", "EUR_USD"])
def test_extension_on_the_crypto_and_forex_calendars(tmp_path, ticker):
    """Every-day and weekday calendars, forex with a rollover rate credited each session."""
    write_strategy(tmp_path, "x-a-2010", strategy_code([ticker], EXIT_RULE.replace("'A'", repr(ticker)), rebalance="D"),
                   valid_meta("x-a-2010", [ticker], rebalance="D"))
    cls = load_strategy_class(discover(tmp_path)[0])

    def mkt(end):
        m = synth_market((ticker,), start="2016-06-01", end=end, seed=9)
        if ticker == "EUR_USD":
            carry = pd.DataFrame({ticker: 0.02 + 0.01 * (m.prices.index.day_of_year % 7)}, index=m.prices.index)
            m = make_market(m.prices, 0.0, None, calendar=m.calendar, carry=carry)
        return m

    old = bt.run_backtest(cls(), mkt("2018-11-20"), cost_bps=4.0)
    assert_same(bt.extend_backtest(cls(), mkt("2018-12-31"), old, 4.0), bt.run_backtest(cls(), mkt("2018-12-31"), cost_bps=4.0))


def test_no_extension_when_it_would_not_be_exact(library):
    cls = load_strategy_class(library[1])
    old = bt.run_backtest(cls(), market("2018-11-30"), cost_bps=10.0)
    assert bt.extend_backtest(cls(), market("2018-12-31"), old, 5.0) is None          # another cost
    assert bt.extend_backtest(cls(), market("2018-12-31"), bt.BacktestResult(
        old.returns, old.gross, old.costs, old.trades, old.holdings, old.funding, flat_bps=10.0), 10.0) is None   # no saved state


def test_run_library_extends_on_new_sessions_and_reruns_when_old_data_changed(tmp_path, library, monkeypatch):
    cache = tmp_path / "runs-cache"
    lib.run_library(library, market("2018-11-30"), cache_dir=cache, workers=1)
    full_calls = []
    real = lib.run_one
    monkeypatch.setattr(lib, "run_one", lambda e, m: full_calls.append(e.id) or real(e, m))

    longer = market("2018-12-31")
    runs = lib.run_library(library, longer, cache_dir=cache, workers=1)
    assert full_calls == []                                            # nothing ran from 2018 again
    assert lib.LAST_REUSE["extended"] == len(library) and lib.LAST_REUSE["rerun"] == 0
    fresh = lib.run_library(library, longer, workers=1)
    for a, b in zip(runs, fresh):
        assert (a.id, a.status, a.error) == (b.id, b.status, b.error)
        assert_same(a.result, b.result)
        assert a.validation == b.validation

    # Old prices of A rewritten: the strategies that read A run in full; the index one is extended.
    full_calls.clear()
    runs = lib.run_library(library, market("2019-01-31", revise=True), cache_dir=cache, workers=1)
    assert sorted(full_calls) == ["exit-a-2010", "mom-b-2011", "mom-c-2012"]
    fresh = lib.run_library(library, market("2019-01-31", revise=True), workers=1)
    for a, b in zip(runs, fresh):
        assert_same(a.result, b.result)


def dividend(m, upto="2018-11-30", factor=0.98):
    """``m`` after a dividend in the new sessions: every adjusted close of A and of index stock
    S03 up to ``upto`` rescaled by one factor (older returns unchanged)."""
    from dataclasses import replace
    px = m.prices.copy()
    px.loc[:upto, "A"] *= factor
    u = m.universes["SP500"]
    upx = u.prices.copy()
    upx.loc[:upto, "S03"] *= factor
    return make_market(px, 0.0, None, universes={"SP500": replace(u, prices=upx)})


def assert_close(a: bt.BacktestResult, b: bt.BacktestResult):
    for name in ("returns", "gross", "costs", "trades"):
        pd.testing.assert_series_equal(getattr(a, name), getattr(b, name), rtol=1e-9, atol=1e-12)
    pd.testing.assert_frame_equal(a.holdings, b.holdings, rtol=1e-9, atol=1e-12)
    assert a.decisions == b.decisions


def test_a_dividend_rescaling_old_prices_still_extends(tmp_path, library, monkeypatch):
    """A dividend rescales every older adjusted close (an S&P 500 stock has one most days):
    the returns are unchanged, so the stored backtests are carried on, not rerun from 2018."""
    cache = tmp_path / "runs-cache"
    lib.run_library(library, market("2018-11-30"), cache_dir=cache, workers=1)
    full_calls = []
    real = lib.run_one
    monkeypatch.setattr(lib, "run_one", lambda e, m: full_calls.append(e.id) or real(e, m))
    longer = dividend(market("2018-12-31"))
    runs = lib.run_library(library, longer, cache_dir=cache, workers=1)
    assert full_calls == [] and lib.LAST_REUSE["extended"] == len(library)
    for a, b in zip(runs, lib.run_library(library, longer, workers=1)):
        assert_close(a.result, b.result)


def test_a_stock_joining_the_index_later_does_not_stop_the_extension(library):
    """Up to the stored run's last session only stocks that were members by then count."""
    from dataclasses import replace
    m = market("2018-12-31")
    u = m.universes["SP500"]
    entry = next(e for e in library if e.id == "index-d-2013")
    h1 = lib.MarketHasher(m).prefix(entry, "2018-02-28")
    mem = u.members.copy()
    mem.loc["2018-12-03":, "S21"] = True                    # a stock joins after the stored run
    joined = make_market(m.prices, 0.0, None, universes={"SP500": replace(u, members=mem)})
    assert lib.MarketHasher(joined).prefix(entry, "2018-02-28") == h1
    mem.loc["2018-02-01":, "S21"] = True                    # ... but a join before it counts
    earlier = make_market(m.prices, 0.0, None, universes={"SP500": replace(u, members=mem)})
    assert lib.MarketHasher(earlier).prefix(entry, "2018-02-28") != h1


def test_data_loaded_for_other_strategies_changes_no_key(library):
    """One strategy more in a run may load another index or ticker; until 2027-01-02 the first one on the
    company accounts made its machine rerun every stock strategy it had."""
    m = market("2018-12-31")
    more = synth_market(("A", "B", "C", "SPY", "SP500", "SP500_ACCOUNTS"), start="2016-06-01",
                        end="2018-12-31", seed=5)
    assert set(more.universes) > set(m.universes)
    wider = make_market(more.prices[[*m.prices.columns, "C"]].assign(**m.prices), 0.0, None,
                        universes=m.universes | {"SP500_ACCOUNTS": more.universes["SP500_ACCOUNTS"]})
    for entry in library:
        assert lib.MarketHasher(wider).strategy(entry) == lib.MarketHasher(m).strategy(entry), entry.id
        assert lib.MarketHasher(wider).prefix(entry, "2018-02-28") == lib.MarketHasher(m).prefix(entry, "2018-02-28")


def test_extended_runs_get_a_periodic_full_rerun(tmp_path, library, monkeypatch):
    cache = tmp_path / "runs-cache"
    lib.run_library(library, market("2018-11-30"), cache_dir=cache, workers=1)
    monkeypatch.setattr(config, "EXTEND_FULL_DAYS", 1)      # due after a day
    lib.run_library(library, market("2018-12-31"), cache_dir=cache, workers=1)
    assert lib.LAST_REUSE["extended"] == 0 and lib.LAST_REUSE["rerun"] == len(library)
    monkeypatch.setattr(config, "EXTEND_FULL_DAYS", 28)
    lib.run_library(library, market("2019-01-04"), cache_dir=cache, workers=1)
    assert lib.LAST_REUSE["extended"] == len(library)
    assert lib._full_rerun_due("x", pd.Timestamp("2018-01-01"), market("2018-03-31"))      # 89 days >= 28..55


def intraday_strategy(universe, times, bar, rule):
    from engine.interface import BaseStrategy

    class S(BaseStrategy):
        pass
    S.universe, S.rebalance, S.lookback = list(universe), "I", 6
    S.decision_times, S.bar, S.fields = list(times), bar, ["close"]
    S.weights = lambda self, prices, ctx: rule(prices, ctx)
    return S()


def i_exit(t):
    """Entry/exit on the bars, reading holdings and entry price; flat or held overnight."""
    def rule(p, ctx):
        x = p[t]
        if ctx.holdings.get(t, 0.0):
            if x.iloc[-1] < ctx.entry_price[t] * 0.997 or (ctx.is_close and x.iloc[-1] < x.iloc[0]):
                return {t: 0.0}
            return None
        return {t: 0.7} if x.iloc[-1] > x.iloc[-3] else None
    return rule


def i_momentum(p, ctx):
    r = p.iloc[-1] / p.iloc[0] - 1
    return {t: (0.5 if r[t] > 0 else -0.3) for t in p.columns}


INTRADAY = [
    (("A", "B"), ["10:00", "13:00", "close"], "1Min", i_exit("A"), "2017-09-01"),
    (("A", "B"), ["close-30", "close"], "30Min", i_momentum, "2017-09-01"),
    (("BTC-USD",), ["06:00", "close"], "1Min", i_exit("BTC-USD"), "2017-12-01"),
    (("EUR_USD",), ["03:00", "close-60", "close"], "1Min", i_exit("EUR_USD"), "2017-12-01"),
]


def cut_intraday(m, end):
    """``m`` as it was on ``end``: daily and minute data up to that session's close."""
    from engine.intraday import IntradayData
    d = m.intraday
    sessions = d.sessions.loc[:end]
    close = sessions["close"].iloc[-1]
    short = make_market(m.prices.loc[:end], 0.0, None, calendar=m.calendar)
    short.intraday = IntradayData.from_minutes({t: r.loc[:close] for t, r in d.raw.items()}, sessions, d.continuous)
    return short


@pytest.mark.parametrize("case", INTRADAY, ids=["stocks-exit", "stocks-momentum", "crypto", "forex"])
def test_an_extended_intraday_backtest_is_exactly_the_full_backtest(case):
    """Intraday strategies resume at the last close too: positions, entries, the pending "close" order."""
    from types import SimpleNamespace
    tickers, times, bar, rule, start = case
    long = synth_market(tickers, start=start, end="2018-03-09", seed=4, intraday=True)
    s = intraday_strategy(tickers, times, bar, rule)
    full = bt.run_backtest(s, long, cost_bps=10.0)
    entry = SimpleNamespace(id="i", meta={"instruments": list(tickers), "rebalance": "I"}, code="c", status="active")
    held = 0
    for end in pd.date_range("2018-02-05", "2018-03-08", freq="3D"):
        short = cut_intraday(long, end)           # the same data, fewer sessions
        old = bt.run_backtest(s, short, cost_bps=10.0)
        assert old.state is not None and old.state["date"] == old.returns.index[-1 - config.RESUME_SESSIONS]
        held += bool(old.state["h"])
        assert (lib.MarketHasher(short).prefix(entry, old.state["date"])
                == lib.MarketHasher(long).prefix(entry, old.state["date"]))
        extended = bt.extend_backtest(s, long, old, 10.0)
        assert extended is not None and len(extended.returns) > len(old.returns)
        assert_same(extended, full)
    assert held                                   # some cuts fall while a position is open


def test_intraday_prefix_ignores_a_dividend_but_not_changed_minutes():
    """Alpaca minutes are raw with per-session factors: a dividend rescales every earlier factor."""
    from types import SimpleNamespace

    from engine.intraday import IntradayData
    long = synth_market(("A",), start="2017-09-01", end="2018-03-09", seed=4, intraday=True)
    d = long.intraday
    entry = SimpleNamespace(id="i", meta={"instruments": ["A"], "rebalance": "I"}, code="c", status="active")
    upto = pd.Timestamp("2018-02-14")
    base = lib.MarketHasher(long).prefix(entry, upto)

    def variant(raw, px_mult):
        m = make_market(long.prices, 0.0, None, calendar=long.calendar)
        m.intraday = IntradayData(d.sessions, {"A": raw}, {"A": (px_mult, d.factors["A"][1])}, d.continuous)
        return lib.MarketHasher(m).prefix(entry, upto)

    k = int(d.sessions.index.get_indexer([pd.Timestamp("2018-03-01")])[0])
    mult = d.factors["A"][0].copy()
    mult[:k] *= 0.98                                # dividend going ex on 2018-03-01
    assert variant(d.raw["A"], mult) == base
    raw = d.raw["A"].copy()
    raw.iloc[100, raw.columns.get_loc("close")] *= 1.01     # an old minute revised
    assert variant(raw, d.factors["A"][0]) != base


def test_extension_in_worker_processes_matches(tmp_path, library):
    cache = tmp_path / "runs-cache"
    lib.run_library(library, market("2018-11-30"), cache_dir=cache, workers=2)
    runs = lib.run_library(library, market("2018-12-31"), cache_dir=cache, workers=2)
    assert lib.LAST_REUSE["extended"] == len(library)
    for a, b in zip(runs, lib.run_library(library, market("2018-12-31"), workers=1)):
        assert_same(a.result, b.result)


def test_only_code_a_backtest_runs_through_counts(monkeypatch):
    """The data loaders reach a backtest only through the data (hashed per strategy), comments not at all."""
    prints = lambda: (lib._engine_fingerprint(False), lib._engine_fingerprint(True))   # noqa: E731
    base, orig = prints(), Path.read_text

    def edited(name, text):
        monkeypatch.setattr(Path, "read_text", lambda p, **kw: orig(p, **kw) + (text if p.name == name else ""))
        return prints()

    for name in ("forex.py", "universe.py", "store.py", "report.py", "ledger.py"):
        assert edited(name, "\nX = 1\n") == base
    assert edited("backtest.py", "\n# a comment\n") == base
    daily, intraday = edited("intraday.py", "\nX = 1\n")
    assert daily == base[0] and intraday != base[1]
    daily, intraday = edited("backtest.py", "\nX = 1\n")
    assert daily != base[0] and intraday != base[1]


def test_the_engine_fingerprint_is_the_same_in_every_process():
    """Python prints a set in another order in every process: HARD_TO_BORROW made every daily run redo
    the whole library from 2026-12-24 to 2026-12-25."""
    code = "from engine import library as l; print(l._engine_fingerprint(), l._engine_fingerprint(True))"
    prints = {subprocess.run([sys.executable, "-c", code], cwd=config.ROOT, env=os.environ | {"PYTHONHASHSEED": seed},
                             capture_output=True, text=True, check=True).stdout for seed in ("1", "2", "3")}
    assert len(prints) == 1


@pytest.mark.parametrize("day", ["2018-11-26", "2018-11-30"])
def test_a_price_corrected_in_the_last_days_is_taken_over(library, day):
    """Yahoo posts some dividends days late: the extension starts again before them."""
    old_market, new_market = market("2018-11-30"), market("2018-12-05")
    px = new_market.prices.copy()
    px.loc[day:, "A"] *= 1.004                       # that day's return corrected by 0.4%
    corrected = make_market(px, 0.0, None, universes=new_market.universes)
    for e in library[:3]:
        cls = load_strategy_class(e)
        old = bt.run_backtest(cls(), old_market, cost_bps=10.0)
        assert_same(bt.extend_backtest(cls(), corrected, old, 10.0), bt.run_backtest(cls(), corrected, cost_bps=10.0))
