"""Dynamically market-hedged price momentum on S&P 500 stocks.

Paper: Geczy, C. C. and Samonov, M. (2016), "Two Centuries of Price-Return
Momentum", Financial Analysts Journal 72(5). doi:10.2469/faj.v72.n5.1

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date, plus SPY for the
   hedge.
2. Momentum signal: for each stock, the return from the close 252 sessions ago
   to the close 21 sessions ago (12-1 months). Drop stocks with missing prices
   over the window.
3. Rank stocks by signal. Go long the top decile at equal weight, totalling
   +0.5 of NAV. Go short the bottom decile at equal weight, totalling -0.5 of NAV.
4. Hedge: build the daily return series of the stock leg over the last 126
   sessions, using the new target weights applied to past stock returns.
   Regress it on SPY daily returns to get beta.
5. State-dependent adjustment: SPY weight = -beta, clipped to [-0.5, 0.5].
   Because beta is re-estimated on a trailing window each month, it follows the
   market state. It tends to be negative after market rebounds, so the hedge
   then becomes a long SPY position.
6. Hold until the next month-end, then recompute everything. The remainder of
   capital stays in cash. Gross exposure is at most 1.5.

Implementation notes
* The decision date's close is the last row of ``prices``. "252 sessions ago"
  is row -253 and "21 sessions ago" is row -22. A stock is dropped if any of its
  closes from row -253 to row -22 (inclusive) is missing. SPY is never ranked.
* Decile size k = floor(n / 10) of the stocks with a valid signal (at least 1
  if there are 2 or more stocks). Ties are broken deterministically by ticker.
* Hedge beta: the target stock weights times each stock's daily returns over
  the last 126 sessions (missing returns set to 0) give the stock leg's daily
  return; beta = cov(leg, SPY) / var(SPY). If the history is too short or SPY's
  variance is zero, the SPY weight is 0.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
* lookback = 260 sessions covers the 253 closes the signal needs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
LONG_DAYS = 252
SKIP_DAYS = 21
DECILE = 10
LEG_GROSS = 0.5
BETA_WINDOW = 126
HEDGE_CAP = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_DAYS + 1:
            return {HEDGE: 0.0}

        stocks = [c for c in prices.columns if c != HEDGE]
        window = prices[stocks].iloc[-(LONG_DAYS + 1):-SKIP_DAYS]
        valid = window.columns[window.notna().all()]
        if len(valid) < 2:
            return {HEDGE: 0.0}

        signal = (window[valid].iloc[-1] / window[valid].iloc[0] - 1.0)
        signal = signal[signal.map(math.isfinite)]
        if len(signal) < 2:
            return {HEDGE: 0.0}

        ranked = signal.sort_index().sort_values(kind="stable")
        k = max(1, len(ranked) // DECILE)
        losers = list(ranked.index[:k])
        winners = list(ranked.index[-k:])

        stock_w = pd.Series(0.0, index=winners + losers)
        stock_w[winners] = LEG_GROSS / k
        stock_w[losers] = -LEG_GROSS / k

        out: dict[str, float] = {t: float(w) for t, w in stock_w.items()}

        recent = prices.iloc[-(BETA_WINDOW + 1):]
        stock_px = recent[list(stock_w.index)]
        stock_ret = (stock_px / stock_px.shift(1) - 1.0).iloc[1:]
        stock_ret = stock_ret.replace([float("inf"), float("-inf")], float("nan")).fillna(0.0)
        leg = stock_ret.mul(stock_w, axis=1).sum(axis=1)
        spy_px = recent[HEDGE]
        spy_ret = (spy_px / spy_px.shift(1) - 1.0).iloc[1:]

        hedge = 0.0
        if len(spy_ret) >= BETA_WINDOW and spy_ret.notna().all():
            var = float(spy_ret.var())
            if math.isfinite(var) and var > 0.0:
                beta = float(leg.cov(spy_ret)) / var
                if math.isfinite(beta):
                    hedge = min(max(-beta, -HEDGE_CAP), HEDGE_CAP)
        out[HEDGE] = float(hedge)
        return out
