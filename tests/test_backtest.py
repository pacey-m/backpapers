"""Backtest arithmetic, execution lag, drift, costs, cash, leverage and OOS rules."""
import pandas as pd
import pytest

from engine import backtest as bt
from engine import config
from engine.interface import BaseStrategy
from helpers import synth_market, synth_prices
from engine.data import make_market

T = pd.Timestamp
F = T("2018-01-02")          # first OOS session
SPREAD = config.BORROW_SPREAD_BPS / 1e4 / 252


def make(weights: dict, rebalance="D", universe=("A", "B")):
    class S(BaseStrategy):
        pass
    S.universe, S.rebalance, S.lookback = list(universe), rebalance, 5
    S.weights = lambda self, prices, ctx: dict(weights)
    return S()


@pytest.fixture
def const_market():
    # A: +1% every day, B: -2% every day, rf 1bp per day.
    return synth_market(daily_returns={"A": 0.01, "B": -0.02}, rf=0.0001)


def test_hand_computed_first_day(const_market):
    res = bt.run_backtest(make({"A": 0.5, "B": 0.3}), const_market, cost_bps=10)
    # Day F: holdings 0.5/0.3 set at the previous close; the 0.2 in cash earns nothing.
    gross = 0.5 * 0.01 + 0.3 * -0.02                          # -0.001
    h_a, h_b = 0.5 * 1.01 / (1 + gross), 0.3 * 0.98 / (1 + gross)  # drifted
    trade = abs(0.5 - h_a) + abs(0.3 - h_b)                   # back to target at the close of F
    cost = 10 / 1e4 * trade * (1 + gross)                     # paid from the account as it is at the close
    assert res.gross.loc[F] == pytest.approx(gross, abs=1e-15)
    assert res.costs.loc[F] == pytest.approx(cost, abs=1e-15)
    assert res.returns.loc[F] == pytest.approx(gross - cost, abs=1e-15)
    assert res.trades.loc[F] == pytest.approx(trade, abs=1e-15)
    assert res.holdings.loc[F].tolist() == pytest.approx([0.5, 0.3])  # post-trade


def test_borrowed_cash_pays_the_cash_rate_and_a_spread(const_market):
    res = bt.run_backtest(make({"A": 1.5}), const_market, cost_bps=0)
    expected = 1.5 * 0.01 + (-0.5) * (0.0001 + SPREAD)
    assert res.returns.loc[F] == pytest.approx(expected, abs=1e-15)


def test_drift_between_rebalances(const_market):
    res = bt.run_backtest(make({"A": 0.5, "B": 0.3}, rebalance="M"), const_market, cost_bps=10)
    # The 2017-12-29 month-end decision executes at the close of Jan 2, so holdings are
    # exactly on target after Jan 2; from Jan 3 they drift until the Jan 31 decision.
    assert res.holdings.loc[F].tolist() == pytest.approx([0.5, 0.3])
    h = [0.5, 0.3]
    for d in res.returns.index[1:6]:  # Jan 3-9 2018: no trades
        g = h[0] * 0.01 + h[1] * -0.02
        assert res.returns.loc[d] == pytest.approx(g, abs=1e-14)
        h = [h[0] * 1.01 / (1 + g), h[1] * 0.98 / (1 + g)]
        assert res.holdings.loc[d].tolist() == pytest.approx(h, abs=1e-14)
        assert res.costs.loc[d] == 0.0


def test_execution_lag_one_session():
    mkt = synth_market(seed=3)
    switch = T("2018-03-14")

    class S(BaseStrategy):
        universe, rebalance, lookback = ["A", "B"], "D", 5

        def weights(self, prices, ctx):
            return {"A": 1.0} if ctx.date >= switch else {}

    res = bt.run_backtest(S(), mkt, cost_bps=0)
    a_ret = mkt.prices["A"].pct_change()
    nxt, nxt2 = res.returns.index[res.returns.index.get_loc(switch) + 1: res.returns.index.get_loc(switch) + 3]
    assert res.holdings.loc[switch, "A"] == 0.0     # decided at the close of t ...
    assert res.holdings.loc[nxt, "A"] == 1.0        # ... bought at the close of t+1
    assert res.returns.loc[nxt] == 0.0              # in cash on t+1
    assert res.returns.loc[nxt2] == pytest.approx(a_ret.loc[nxt2])  # first exposed return


def test_forced_initial_allocation_and_no_pre_oos_returns():
    mkt = synth_market(seed=1)
    res = bt.run_backtest(make({"A": 1.0}, rebalance="M"), mkt)
    assert res.returns.index[0] == F
    assert res.decisions[0] == T("2017-12-28")      # decided 2 sessions before F, bought 2017-12-29
    assert res.returns.loc[F] == pytest.approx(mkt.prices["A"].pct_change().loc[F])
    assert res.costs.sum() == 0.0                   # the initial purchase is before OOS_START
    assert res.nav.iloc[-1] == pytest.approx(mkt.prices["A"].iloc[-1] / mkt.prices["A"].loc[T("2017-12-29")])


def test_result_refuses_dates_before_oos_start():
    s = pd.Series([0.0], index=[T("2017-12-29")])
    with pytest.raises(ValueError, match="before OOS_START"):
        bt.BacktestResult(returns=s, gross=s, costs=s, trades=s, holdings=s.to_frame(), funding=s)


def test_late_inception_too_short_raises():
    px = synth_prices()   # ends 2018-12-31
    # B starts trading 2017-12-27: the 5-row window of the first decision (2017-12-28) would have NaNs,
    # and a late start leaves about one year, less than MIN_BACKTEST_YEARS.
    px.loc[px.index < T("2017-12-27"), "B"] = float("nan")
    mkt = make_market(px, 0.0)
    with pytest.raises(bt.StrategyError, match="MIN_BACKTEST_YEARS"):
        bt.run_backtest(make({"A": 0.5, "B": 0.5}, rebalance="M"), mkt)


def test_late_inception_starts_backtest_later():
    px = synth_prices(end="2022-12-30")
    born = T("2019-03-01")
    px.loc[px.index < born, "B"] = float("nan")
    mkt = make_market(px, 0.0)
    res = bt.run_backtest(make({"A": 0.5, "B": 0.5}, rebalance="M"), mkt)
    idx = mkt.prices.index
    p = idx.get_loc(born)
    first = idx[p + 5 + config.EXEC_LAG]                      # lookback 5 sessions, then the lag
    assert res.returns.index[0] == first and res.start_note.startswith("B is priced only from 2019-03-01")
    assert res.decisions[0] == idx[p + 5 - 1]                 # the window [p, p+4] is fully priced
    assert res.costs.loc[first] == 0.0                         # bought at the close before the start
    r = mkt.prices.pct_change().loc[first]
    assert res.gross.loc[first] == pytest.approx(0.5 * r["A"] + 0.5 * r["B"], abs=1e-15)
    # without the late instrument the same strategy still starts on OOS_START
    full = bt.run_backtest(make({"A": 0.5, "B": 0.5}, rebalance="M"), make_market(synth_prices(end="2022-12-30"), 0.0))
    assert full.returns.index[0] == F and full.start_note is None


def test_lookback_longer_than_downloaded_history_raises():
    mkt = synth_market()   # every ticker priced from the first row (2016-06-01)
    s = make({"A": 1.0}, rebalance="M")
    s.lookback = 2000
    with pytest.raises(bt.StrategyError, match="MIN_BACKTEST_YEARS"):
        bt.run_backtest(s, mkt)


def test_a_long_lookback_starts_the_backtest_later():
    mkt = make_market(synth_prices(end="2022-12-30"), 0.0)
    seen = []
    s = make({"A": 1.0}, rebalance="M")
    s.lookback = 800
    type(s).weights = lambda self, prices, ctx: seen.append(len(prices)) or {"A": 1.0}
    res = bt.run_backtest(s, mkt)
    assert res.returns.index[0] == mkt.prices.index[800 + config.EXEC_LAG] > F and set(seen) == {800}
    assert "needs 800 sessions" in res.start_note


def test_an_expanding_strategy_sees_every_session_since_all_are_priced():
    """Rules on all past data failed for want of it ("lookback" was a fixed number; 5 of 13 papers on 2027-01-02)."""
    px = synth_prices(end="2022-12-30")
    px.iloc[:40, px.columns.get_loc("B")] = float("nan")            # B is priced from row 40 on
    mkt = make_market(px, 0.0)
    seen = []
    s = make({"A": 1.0}, rebalance="M")
    type(s).weights = lambda self, prices, ctx: seen.append((prices.index[0], len(prices), ctx.date)) or {"A": 1.0}
    s.expanding, s.universe = True, ["A", "B"]
    res = bt.run_backtest(s, mkt)
    assert {first for first, _, _ in seen} == {px.index[40]}
    assert all(n == px.index.get_loc(d) - 40 + 1 for _, n, d in seen) and len({n for _, n, _ in seen}) == len(seen)
    assert res.returns.index[0] == F
    window = bt.price_window(mkt, s, 300)
    assert len(window) == 261 and window.index[-1] == px.index[300]
    s.lookback = 800                                                # the least it needs still delays the start
    assert bt.run_backtest(s, mkt).returns.index[0] == px.index[40 + 800 + config.EXEC_LAG]


def test_gap_inside_window_raises():
    px = synth_prices()
    px.loc[T("2018-03-05"):T("2018-03-07"), "B"] = float("nan")
    with pytest.raises(bt.StrategyError, match="missing prices for \\['B'\\]"):
        bt.run_backtest(make({"A": 1.0}, rebalance="D"), make_market(px, 0.0))


def test_bad_weights_raise():
    mkt = synth_market()
    with pytest.raises(bt.StrategyError, match="MAX_GROSS_LEVERAGE"):
        bt.run_backtest(make({"A": 3.0}), mkt)
    with pytest.raises(bt.StrategyError, match="not in universe"):
        bt.run_backtest(make({"ZZZ": 0.1}), mkt)

    class Boom(BaseStrategy):
        universe, rebalance, lookback = ["A"], "M", 5

        def weights(self, prices, ctx):
            raise ZeroDivisionError("oops")

    with pytest.raises(bt.StrategyError, match="ZeroDivisionError"):
        bt.run_backtest(Boom(), mkt)


def test_strategy_sees_only_lookback_rows_up_to_decision_date():
    mkt = synth_market()
    seen = []

    class S(BaseStrategy):
        universe, rebalance, lookback = ["A", "B"], "M", 7

        def weights(self, prices, ctx):
            seen.append((ctx.date, prices.index[-1], len(prices)))
            return {}

    bt.run_backtest(S(), mkt)
    assert all(d == last and n == 7 for d, last, n in seen)


def test_a_bankrupt_account_stops_at_minus_100_percent():
    mkt = synth_market(daily_returns={"A": 0.05, "B": 0.0})         # A rises 5% a day
    s = make({"A": -1.0}, rebalance="M")                            # short it, reset only monthly
    res = bt.run_backtest(s, mkt, cost_bps=10)
    bust = res.returns.index[int((res.returns <= -1.0).to_numpy().argmax())]
    assert res.returns.loc[bust] == pytest.approx(-1.0, abs=1e-12)
    after = res.returns.index > bust
    assert (res.returns[after] == 0).all() and (res.trades[after] == 0).all()
    assert (res.holdings.loc[bust:] == 0).all().all()
    assert res.nav.min() >= 0.0 and len(res.returns) == len(mkt.prices.loc["2018-01-01":])
    assert bt.extend_backtest(s, mkt, res, 10) is None              # never brought back to life


def test_a_strategy_that_never_trades_is_an_error(const_market):
    with pytest.raises(bt.StrategyError, match="never took a position"):
        bt.check_traded(bt.run_backtest(make({"A": 0.0, "B": 0.0}), const_market))
    held = bt.run_backtest(make({"A": 1.0}), const_market)
    assert bt.check_traded(held) is held
