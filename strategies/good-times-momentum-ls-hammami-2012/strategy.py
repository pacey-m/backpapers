"""Momentum long-short active only in good economic times.

Paper: Hammami, Y. (2012), "Momentum investing across economic states:
evidence of market inefficiency in good times", Applied Financial Economics.
doi:10.1080/09603107.2012.705426

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). SPY is
   used only for the state signal and always has weight 0.
2. Decide at each month-end. Economic-state proxy (good times): SPY's
   month-end close is above its 12-month simple average of month-end closes
   (the last 12 month-ends including the current one) AND SPY's trailing
   12-month return is positive. Otherwise it is bad times.
3. Momentum signal for each stock: cumulative return from the close 12 months
   ago (about 252 sessions) to the close 1 month ago (about 21 sessions),
   which skips the most recent month. Exclude stocks with missing data.
4. If it is good times: rank stocks by the signal, go long the top decile
   (equal weight, total +0.5) and short the bottom decile (equal weight,
   total -0.5), so gross exposure is 1.0.
5. If it is bad times: hold no positions (all cash, all weights 0).
6. Hold until the next month-end, then recompute.

Implementation notes
* Month-end closes are the last close of each calendar month in the window;
  the decision date's close is the latest one. (The engine's forced first
  decision is not a month-end; there the latest close stands in for it.)
* "12 months ago" = 252 sessions before the decision date (prices.iloc[-253]);
  "1 month ago" = 21 sessions before (prices.iloc[-22]). SPY's trailing
  12-month return uses the same 252-session span.
* Fewer than 253 rows or fewer than 12 SPY month-ends: hold cash.
* A stock is excluded if its price is missing or non-positive at either
  signal endpoint or on the decision date.
* Decile size k = max(1, floor(n / 10)) over the n stocks with a signal;
  at least 2 stocks are needed. Ties are broken by ticker (stable sort on
  a ticker-sorted series).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_TICKER = "SPY"
SMA_MONTHS = 12
YEAR = 252
MONTH = 21
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {SIGNAL_TICKER: 0.0}
        if len(prices) < YEAR + 1 or SIGNAL_TICKER not in prices.columns:
            return cash

        # Economic state from SPY.
        spy = prices[SIGNAL_TICKER]
        month_end = spy.groupby(spy.index.to_period("M")).last().dropna()
        if len(month_end) < SMA_MONTHS:
            return cash
        sma = float(month_end.iloc[-SMA_MONTHS:].mean())
        spy_now = float(spy.iloc[-1])
        spy_past = float(spy.iloc[-1 - YEAR])
        if not (spy_past > 0.0 and spy_now > sma and spy_now / spy_past - 1.0 > 0.0):
            return cash

        # Momentum signal (12-1) for the index members.
        stocks = prices.drop(columns=[SIGNAL_TICKER])
        start = stocks.iloc[-1 - YEAR]
        end = stocks.iloc[-1 - MONTH]
        now = stocks.iloc[-1]
        valid = (start > 0) & (end > 0) & (now > 0)
        signal = (end[valid] / start[valid] - 1.0).dropna().sort_index()
        n = len(signal)
        if n < 2:
            return cash
        k = max(1, n // 10)

        longs = signal.sort_values(ascending=False, kind="mergesort").index[:k]
        shorts = signal.sort_values(ascending=True, kind="mergesort").index[:k]

        out: dict[str, float] = {SIGNAL_TICKER: 0.0}
        for t in longs:
            out[str(t)] = float(SIDE_WEIGHT / k)
        for t in shorts:
            out[str(t)] = float(-SIDE_WEIGHT / k)
        return out
