"""Daily opens, highs, lows and volume (engine/bars.py)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import bars, config, library, store
from engine.interface import BaseStrategy
from engine.loader import load_entry
from engine.validate import validate
from helpers import synth_market, valid_meta

DAYS = pd.to_datetime(["2018-01-02", "2018-01-03", "2018-01-04", "2018-01-05"])


def raw(closes, factor=1.0) -> pd.DataFrame:
    c = pd.Series(closes, index=DAYS[: len(closes)], dtype=float) * factor
    return pd.DataFrame({"open": c * 0.99, "high": c * 1.02, "low": c * 0.97, "close": c, "volume": 1000.0 / factor})


def test_a_split_or_dividend_leaves_the_stored_rows_as_they_are(tmp_path):
    bars.add(tmp_path, "nyse", "A", raw([10, 11, 12]), DAYS[1])
    first = bars.path(tmp_path, "nyse", "A").read_text()
    assert len(first.splitlines()) == 3                                     # nothing after ``end``
    bars.add(tmp_path, "nyse", "A", raw([10, 11, 12, 13], factor=0.5), DAYS[3])      # a 2-for-1 split since
    now = bars.path(tmp_path, "nyse", "A").read_text()
    assert now.startswith(first) and len(now.splitlines()) == 5
    rows = bars.read(tmp_path, "nyse", "A")
    assert rows["high"].tolist() == pytest.approx([1.02] * 4)
    assert rows["dollars"].tolist() == pytest.approx([10000, 11000, 12000, 13000])


def test_the_close_lies_within_the_range():
    r = raw([10.0])
    r["high"], r["low"] = 9.9, 9.95
    got = bars.ratios(r).iloc[0]
    assert got["high"] == 1.0 and got["low"] <= got["open"] <= got["high"]


class Seen(BaseStrategy):
    universe = ["A", "B"]
    rebalance = "W"
    lookback = 30
    fields = ["high", "low", "volume"]
    calls: list = []

    def weights(self, prices, ctx):
        self.calls.append((prices, ctx))
        return {prices.columns[0]: 0.5}


def test_a_strategy_sees_the_bars_of_its_own_window_and_nothing_later():
    market = synth_market(("A", "B"))
    Seen.calls = []
    bt.run_backtest(Seen(), market)
    assert len(Seen.calls) > 20
    for prices, ctx in Seen.calls:
        assert set(ctx.bars) == {"high", "low", "volume"}
        for table in ctx.bars.values():
            assert table.index.equals(prices.index) and list(table.columns) == list(prices.columns)
            assert table.index[-1] == ctx.date and not table.isna().any().any()
        assert (ctx.bars["high"] >= prices - 1e-9).all().all() and (ctx.bars["low"] <= prices + 1e-9).all().all()
        dollars = (ctx.bars["volume"] * prices)["A"]
        assert np.allclose(dollars, market.bars.rows("A")["dollars"].loc[prices.index])


def test_strategies_on_closes_get_none():
    class Plain(Seen):
        fields = ["close"]
        calls = []
    bt.run_backtest(Plain(), synth_market(("A", "B")))
    assert all(ctx.bars == {} for _, ctx in Plain.calls)


def test_an_index_strategy_sees_the_bars_of_the_days_members():
    class Index(Seen):
        universe = ["SP500", "SPY"]
        calls = []
    market = synth_market(("SP500", "SPY"), start="2015-01-02")
    bt.run_backtest(Index(), market)
    for prices, ctx in Index.calls:
        assert list(ctx.bars["volume"].columns) == list(prices.columns)
        assert ctx.bars["high"].isna().equals(prices.isna())


CODE = '''
from engine.interface import BaseStrategy


class Strategy(BaseStrategy):
    universe = ["A", "B"]
    rebalance = "M"
    lookback = 20
    fields = ["volume"]

    def weights(self, prices, ctx):
        busy = ctx.bars["volume"].mean()
        return {"A": 1.0} if busy["A"] > busy["B"] else {"B": 1.0}
'''


@pytest.fixture
def entry(tmp_path):
    d = tmp_path / "busy-test-2020"
    d.mkdir()
    store.write_json(d / "meta.json", valid_meta("busy-test-2020", ["A", "B"]))
    (d / "strategy.py").write_text(CODE)
    return load_entry(d)


def test_missing_bars_fail_validation_and_new_ones_change_the_fingerprint(entry):
    market = synth_market(("A", "B"))
    report, _ = validate(entry, market)
    assert report["passed"], report
    key, before = library.MarketHasher(market).strategy(entry), library.MarketHasher(market).prefix(entry, "2018-06-29")
    rows = market.bars.rows("A")
    rows.loc[rows.index[-1], "dollars"] *= 2
    assert library.MarketHasher(market).strategy(entry) != key
    assert library.MarketHasher(market).prefix(entry, "2018-06-29") == before
    market.bars = bars.DailyBars(lambda t: None)
    report, _ = validate(entry, market)
    assert not report["passed"] and "no daily bars for A, B" in str(report)


def test_currencies_have_closes_only(entry):
    from engine.validate import check_interface

    class Fx(Seen):
        universe = ["EUR_USD"]
    assert "closes only" in check_interface(Fx, {"rebalance": "W"})["detail"]


def test_a_few_sessions_without_trades_repeat_the_last_close():
    data = synth_market(("A", "B"), start="2017-01-03", end="2018-06-29", intraday=True).intraday
    before = data.filled("A")["close"].copy()
    _, sid, starts, _ = data.grid()
    days = data.raw["A"].index.normalize()
    sessions = data.sessions.index
    gone = list(sessions[100:103]) + list(sessions[200:207]) + list(sessions[-2:])
    data.raw["A"] = data.raw["A"][~days.isin(gone)]
    data._cache.clear()
    now = data.filled("A")
    assert (now["close"][starts[100]:starts[103]] == before[starts[100] - 1]).all()
    assert (now["volume"][starts[100]:starts[103]] == 0).all()
    assert np.isnan(now["close"][starts[200]:starts[207]]).all()                      # too long a gap
    assert data.last_session(["A"]) == len(sessions) - 3                              # nothing past the last trade
