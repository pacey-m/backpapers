"""What trading and holding cost (engine/costs.py)."""
import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import calendar as cal
from engine import config, costs
from engine.data import make_market
from engine.interface import BaseStrategy
from helpers import synth_prices

T = pd.Timestamp
F = T("2018-01-02")


def hold(target, rebalance="M"):
    class S(BaseStrategy):
        universe, lookback = list(target), 5

        def weights(self, prices, ctx):
            return dict(target)
    S.rebalance = rebalance
    return S()


def flat(tickers, rf=0.0, **kw):
    """Prices that never move: a return is then only costs."""
    px = synth_prices(tickers, end="2018-06-29", daily_returns={t: 0.0 for t in tickers})
    return make_market(px, rf, **kw)


def test_a_trade_costs_half_the_tickers_own_spread_plus_commission():
    c = costs.of(flat(("SPY", "THIN", "NEW"), spreads={"SPY": 0.1, "THIN": 12.0}), ["SPY", "THIN", "NEW"])
    want = [config.COST_BPS + 0.1, config.COST_BPS + 12.0, config.COST_BPS + config.HALF_SPREAD_BPS]
    assert c.trade * 1e4 == pytest.approx(want)
    assert c.trading(np.array([1.0, -0.5, 0.0])) == pytest.approx((want[0] + 0.5 * want[1]) / 1e4)
    assert costs.of(flat(("SPY",)), ["SPY"], flat_bps=7.0).trade * 1e4 == pytest.approx([7.0])


def test_shorts_pay_a_fee_and_hard_to_borrow_funds_a_higher_one():
    assert "UVXY" in config.HARD_TO_BORROW
    mkt = flat(("SPY", "UVXY"))
    for ticker, fee in (("SPY", config.SHORT_BORROW_BPS), ("UVXY", config.HARD_TO_BORROW_BPS)):
        res = bt.run_backtest(hold({"SPY": 0.0, "UVXY": 0.0} | {ticker: -1.0}), mkt)
        assert res.gross.loc[F] == pytest.approx(-fee / 1e4 / 252)
    assert bt.run_backtest(hold({"SPY": 1.0, "UVXY": 0.0}), mkt).returns.abs().max() == 0.0


def test_only_borrowed_cash_pays_interest():
    mkt = flat(("A", "B"), rf=0.0002)
    rate = 0.0002 + config.BORROW_SPREAD_BPS / 1e4 / 252
    assert bt.run_backtest(hold({"A": 1.0, "B": 0.5}), mkt).gross.loc[F] == pytest.approx(-0.5 * rate)
    assert bt.run_backtest(hold({"A": 0.5, "B": 0.5}), mkt).returns.loc[F] == 0.0
    # long 100%, short 100%: the short's proceeds stay with the broker, nothing is borrowed in cash
    assert bt.run_backtest(hold({"A": 1.0, "B": -1.0}), mkt).gross.loc[F] == pytest.approx(-config.SHORT_BORROW_BPS / 1e4 / 252)


@pytest.mark.parametrize("weights, invested", [({"A": 0.6, "B": 0.0}, 0.6), ({"A": 1.0, "B": 0.5}, 1.0),
                                              ({"A": 0.5, "B": -0.5}, 0.0), ({"A": -0.5, "B": 0.0}, -0.5)])
def test_funding_counts_the_cash_tied_up(weights, invested):
    res = bt.run_backtest(hold(weights, "D"), flat(("A", "B"), rf=0.0002))
    assert res.funding.iloc[5] == pytest.approx(invested * 0.0002, rel=1e-3)


def test_futures_and_currencies_have_no_funding():
    px = synth_prices(("ES=F",), end="2018-06-29", calendar=cal.FUTURES)
    res = bt.run_backtest(hold({"ES=F": 1.0}), make_market(px, 0.0002, calendar=cal.FUTURES))
    assert (res.funding == 0).all()


def test_the_result_reports_the_average_cost_of_its_trades():
    px = synth_prices(("A", "B"), end="2018-06-29")
    res = bt.run_backtest(hold({"A": 0.5, "B": 0.5}, "D"), make_market(px, spreads={"A": 1.0, "B": 3.0}))
    assert res.cost_bps == pytest.approx(config.COST_BPS + 2.0, rel=0.02)
    assert bt.run_backtest(hold({"A": 1.0}), make_market(px)).cost_bps is None        # nothing traded after the start