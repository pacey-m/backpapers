"""Extending a stored backtest by the new sessions gives exactly the full backtest (engine/backtest.py:
extend_backtest), and run_library extends only when the old data is unchanged (report.MarketHasher.prefix)."""
from pathlib import Path

import pandas as pd
import pytest

from engine import backtest as bt
from engine import report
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


@pytest.fixture
def library(tmp_path):
    sdir = tmp_path / "strategies"
    for sid, uni, body, reb in CASES:
        write_strategy(sdir, sid, strategy_code(uni, body, rebalance=reb), valid_meta(sid, uni, rebalance=reb))
    return discover(sdir)


def assert_same(a: bt.BacktestResult, b: bt.BacktestResult):
    for name in ("returns", "gross", "costs", "trades", "rf"):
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
        assert old.state is not None and old.state["date"] == old.returns.index[-1]
        extended = bt.extend_backtest(cls(), long, old, 10.0)
        assert extended is not None, e.id
        assert_same(extended, bt.run_backtest(cls(), long, cost_bps=10.0))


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
        old.returns, old.gross, old.costs, old.trades, old.holdings, old.rf), 10.0) is None   # no saved state


def test_run_library_extends_on_new_sessions_and_reruns_when_old_data_changed(tmp_path, library, monkeypatch):
    cache = tmp_path / "runs-cache"
    report.run_library(library, market("2018-11-30"), cache_dir=cache, workers=1)
    full_calls = []
    real = report.run_one
    monkeypatch.setattr(report, "run_one", lambda e, m: full_calls.append(e.id) or real(e, m))

    longer = market("2018-12-31")
    runs = report.run_library(library, longer, cache_dir=cache, workers=1)
    assert full_calls == []                                            # nothing ran from 2018 again
    assert report.LAST_REUSE["extended"] == len(library) and report.LAST_REUSE["rerun"] == 0
    fresh = report.run_library(library, longer, workers=1)
    for a, b in zip(runs, fresh):
        assert (a.id, a.status, a.error) == (b.id, b.status, b.error)
        assert_same(a.result, b.result)
        assert a.validation == b.validation

    # Old prices of A rewritten: the strategies that read A run in full; the index one is extended.
    full_calls.clear()
    runs = report.run_library(library, market("2019-01-31", revise=True), cache_dir=cache, workers=1)
    assert sorted(full_calls) == ["exit-a-2010", "mom-b-2011", "mom-c-2012"]
    fresh = report.run_library(library, market("2019-01-31", revise=True), workers=1)
    for a, b in zip(runs, fresh):
        assert_same(a.result, b.result)


def test_extension_in_worker_processes_matches(tmp_path, library):
    cache = tmp_path / "runs-cache"
    report.run_library(library, market("2018-11-30"), cache_dir=cache, workers=2)
    runs = report.run_library(library, market("2018-12-31"), cache_dir=cache, workers=2)
    assert report.LAST_REUSE["extended"] == len(library)
    for a, b in zip(runs, report.run_library(library, market("2018-12-31"), workers=1)):
        assert_same(a.result, b.result)


def test_a_data_loader_change_does_not_rerun_daily_strategies(monkeypatch):
    """forex.py, futures.py, ... reach a backtest only through the data (hashed per strategy)."""
    base = report._engine_fingerprint(False), report._engine_fingerprint(True)
    orig = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda p: orig(p) + (b"#changed" if p.name == "forex.py" else b""))
    assert (report._engine_fingerprint(False), report._engine_fingerprint(True)) == base
    monkeypatch.setattr(Path, "read_bytes", lambda p: orig(p) + (b"#changed" if p.name == "intraday.py" else b""))
    assert report._engine_fingerprint(False) == base[0] and report._engine_fingerprint(True) != base[1]
    monkeypatch.setattr(Path, "read_bytes", lambda p: orig(p) + (b"#changed" if p.name == "backtest.py" else b""))
    assert report._engine_fingerprint(False) != base[0]
