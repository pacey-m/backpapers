"""Entry/exit strategies: "keep as held" (None), ctx.holdings and position entry dates/prices."""
import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import ledger
from engine.data import make_market
from engine.interface import BaseStrategy
from helpers import synth_market

T = pd.Timestamp


class Timed(BaseStrategy):
    """Enter on the 3rd session of a month, exit after holding for 5 sessions, otherwise no change."""
    universe, rebalance, lookback = ["A", "B"], "D", 30

    def weights(self, prices, ctx):
        if "A" in ctx.holdings:
            return {"A": 0.0} if ctx.sessions_held("A", prices) >= 5 else None
        return {"A": 0.6, "B": 0.3} if ctx.session_of_month == 3 else None


class Recorder(Timed):
    seen: list = []

    def weights(self, prices, ctx):
        Recorder.seen.append((ctx, prices.index[-1]))
        return super().weights(prices, ctx)


@pytest.fixture(scope="module")
def mkt():
    return synth_market(end="2018-06-29", seed=7)


def test_none_means_no_trade_and_positions_drift(mkt):
    res = bt.run_backtest(Timed(), mkt, cost_bps=10)
    traded = res.trades[res.trades > 0].index
    # Only entries (session after the 3rd of the month) and exits trade: two trades a month at most.
    assert 0 < len(traded) <= 2 * 6
    held = res.holdings["A"] > 0
    for prev, day in zip(res.returns.index[:-1], res.returns.index[1:]):
        if held[prev] and held[day] and res.trades[day] == 0:
            r = mkt.prices[["A", "B"]].pct_change().loc[day].to_numpy()
            h = res.holdings.loc[prev].to_numpy()
            g = float(h @ r)
            assert res.holdings.loc[day].to_numpy() == pytest.approx(h * (1 + r) / (1 + g))


def test_ctx_reports_holdings_and_entry(mkt):
    Recorder.seen = []
    res = bt.run_backtest(Recorder(), mkt, cost_bps=0)
    checked = 0
    for ctx, last in Recorder.seen:
        assert last == ctx.date
        if ctx.date < res.holdings.index[0]:
            continue
        expect = {t: w for t, w in res.holdings.loc[ctx.date].items() if w != 0}
        assert ctx.holdings == pytest.approx(expect)
        assert set(ctx.entry_date) == set(expect) == set(ctx.entry_price)
        for t, d in ctx.entry_date.items():
            # opened at d's close: flat the session before, held since
            before = res.holdings.index[res.holdings.index.get_loc(d) - 1]
            assert res.holdings.loc[before, t] == 0 and (res.holdings.loc[d:ctx.date, t] > 0).all()
            assert ctx.entry_price[t] == mkt.prices.loc[d, t]
            checked += 1
    assert checked > 10


def test_none_for_one_ticker_keeps_it_and_trades_the_rest():
    mkt = synth_market(end="2018-03-30", seed=2)

    class Keep(BaseStrategy):
        universe, rebalance, lookback = ["A", "B"], "D", 5

        def weights(self, prices, ctx):
            if not ctx.holdings:
                return {"A": 0.5, "B": 0.5}
            return {"A": None, "B": 0.0}

    res = bt.run_backtest(Keep(), mkt, cost_bps=10)
    assert (res.holdings["B"] == 0).all()           # B sold at the first decision after entry
    assert (res.holdings["A"] > 0).all()
    # After B is gone, A is never traded again.
    assert (res.trades.iloc[1:] == 0).all()


def test_kept_positions_count_toward_leverage():
    mkt = synth_market(end="2018-03-30")

    class Lev(BaseStrategy):
        universe, rebalance, lookback = ["A", "B"], "D", 5

        def weights(self, prices, ctx):
            return {"A": 1.5} if not ctx.holdings else {"A": None, "B": 0.8}

    with pytest.raises(bt.StrategyError, match="MAX_GROSS_LEVERAGE"):
        bt.run_backtest(Lev(), mkt)


def test_flip_from_long_to_short_starts_a_new_entry():
    idx = pd.DatetimeIndex([T("2018-01-02"), T("2018-01-03"), T("2018-01-04"), T("2018-01-05")])
    hist = pd.DataFrame({"A": [0.5, 0.6, -0.4, -0.5], "B": [0.0, 0.2, 0.3, 0.3], "C": [0.1, 0.0, 0.0, 0.0]},
                        index=idx)
    assert bt.entry_rows(hist, ["A", "B", "C", "D"], idx) == [2, 1, -1, -1]


def test_live_ledger_rebuilds_entries_and_matches_the_backtest(tmp_path, mkt):
    full = bt.run_backtest(Timed(), mkt, cost_bps=5.0)
    d = full.returns.index
    reg = {}

    def track(end):
        idx = mkt.prices.index[mkt.prices.index <= end]
        m = make_market(mkt.prices.loc[idx], mkt.rf.loc[idx])
        return ledger.track_strategy(reg, "s", "h", Timed(), m, 5.0, bt.run_backtest(Timed(), m, 5.0), tmp_path)

    track(d[20])
    # One session at a time, so every exit depends on an entry dated from the recorded rows
    # (or, for a position open at live_start, from the backtest).
    for k in range(21, 80):
        track(d[k])
    rows = ledger.read_rows(tmp_path, "s")
    assert list(rows.index) == list(d[21:80])
    assert rows["ret"].to_numpy() == pytest.approx(full.returns.iloc[21:80].to_numpy(), abs=1e-9)
    assert np.count_nonzero(rows["cost"].to_numpy()) >= 4
