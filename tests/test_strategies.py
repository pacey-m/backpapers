"""The real strategies/<id>/strategy.py files, on synthetic data.

* Every strategy with code imports, matches the interface, and backtests with
  sane weights that a broker would let the account hold (engine/margin.py; meta.json
  is not checked here; run.py does that on real data).
* Turn-of-the-month earns exactly the last session of each month and the first
  three of the next.

The library grows by hundreds of strategies, so ``BACKPAPERS_TEST_ONLY`` (comma-separated
ids) limits the per-strategy tests to those strategies: the pipeline's publish gate tests
just the new one, CI just the ones a push adds or changes, and "-" tests none (the
scheduled runs, which change no code). Unset: every strategy. ``BACKPAPERS_TEST_SHARD`` = "3/8"
tests the third of eight equal parts of them (CI runs the parts side by side).
"""
import json
import os

import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import config, intraday, margin
from engine.interface import BaseStrategy
from engine.library import shard_of
from engine.loader import discover, load_strategy_class
from helpers import synth_market

ONLY = {s.strip() for s in os.environ.get("BACKPAPERS_TEST_ONLY", "").split(",") if s.strip()}
PART, PARTS = (int(x) for x in os.environ.get("BACKPAPERS_TEST_SHARD", "1/1").split("/"))
ENTRIES = [e for e in discover() if e.code is not None and (not ONLY or e.id in ONLY) and shard_of(e.id, PARTS) == PART - 1]


def made_up_market(cls):
    """(synthetic market, first session the strategy can report): a year longer, until a strategy that needs a
    long history has some months of backtest ("Late start" in engine/interface.py)."""
    intraday_ = cls.rebalance == "I"            # minute data: Alpaca's history starts in 2016
    first, year = ("2016-01-04", 2018) if intraday_ else ("2015-01-02", 2019)
    for more in range(9):
        mkt = synth_market(tickers=tuple(cls.universe), start=first, end=f"{year + more}-06-28", seed=11, intraday=intraday_)
        try:
            own = mkt.for_universe(cls.universe)
            start, _ = intraday.report_start(cls, own) if intraday_ else bt.report_start(own, cls.universe, cls.lookback)
            return mkt, start
        except bt.StrategyError as exc:
            late = exc
    raise late


def check_on_synthetic_data(cls, monkeypatch):
    monkeypatch.setattr(config, "MIN_BACKTEST_YEARS", 0.4)      # the real prices decide that (engine.validate)
    mkt, start = made_up_market(cls)
    res = bt.run_backtest(cls(), mkt)
    # first session on/after OOS_START: 2018-01-02 on NYSE, 2018-01-01 for crypto (every day) and forex (a Monday)
    assert mkt.prices.index[bt.first_oos_index(mkt.prices.index)] == pd.Timestamp(
        "2018-01-01" if mkt.calendar in ("crypto", "forex") else "2018-01-02")
    assert res.returns.index[0] == start >= pd.Timestamp(config.OOS_START)
    assert np.isfinite(res.returns).all()
    # What a strategy chooses is limited at every decision (bt.check_weights). Where prices take its
    # positions afterwards is limited only by what a broker lets an account hold.
    assert margin.used(res.holdings).max() <= 1.0
    return res


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda e: e.id)
def test_strategy_runs_on_synthetic_data(entry, monkeypatch):
    check_on_synthetic_data(load_strategy_class(entry), monkeypatch)


@pytest.mark.parametrize("rebalance, lookback, expanding, year", [
    ("M", 260, False, 2018), ("M", 1300, False, 2020), ("D", 1512, True, 2021), ("I", 800, False, 2018)])
def test_a_strategy_that_needs_a_long_history_passes_too(monkeypatch, rebalance, lookback, expanding, year):
    """The publish gate runs this file: until 2027-01-02 it refused every strategy that starts after 2018."""
    class Long(BaseStrategy):
        universe = ["SPY"]

        def weights(self, prices, ctx):
            return {"SPY": 1.0}
    Long.rebalance, Long.lookback, Long.expanding = rebalance, lookback, expanding
    if rebalance == "I":
        Long.decision_times, Long.bar = ["10:00"], "1Day"
    assert check_on_synthetic_data(Long, monkeypatch).returns.index[0].year >= year


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda e: e.id)
def test_universe_and_rebalance_match_meta(entry):
    meta = json.loads((entry.dir / "meta.json").read_text(encoding="utf-8"))
    cls = load_strategy_class(entry)
    assert set(cls.universe) == set(meta["instruments"])
    assert cls.rebalance == meta["rebalance"]


def test_turn_of_month_window():
    entry = next((e for e in ENTRIES if e.id == "turn-of-month-mcconnell-2008"), None)
    if entry is None:
        pytest.skip("not selected")
    cls = load_strategy_class(entry)
    mkt = synth_market(tickers=("SPY",), start="2017-06-01", end="2019-12-31", seed=2, rf=0.0)
    res = bt.run_backtest(cls(), mkt, cost_bps=0.0)
    spy = mkt.prices["SPY"].pct_change().reindex(res.returns.index)
    flags = mkt.cal.reindex(res.returns.index)
    window = (flags["sessions_left_in_month"] == 0) | (flags["session_of_month"] <= 3)
    assert window.sum() == 4 * 24  # 24 months, 4 sessions each
    np.testing.assert_allclose(res.returns[window], spy[window], atol=1e-14)
    np.testing.assert_allclose(res.returns[~window], 0.0, atol=1e-14)
