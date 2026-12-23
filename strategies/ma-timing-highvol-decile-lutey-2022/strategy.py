"""Moving-average timing of high-volatility S&P 500 stocks.

Paper: Lutey, M. (2022), "Robust Testing for Bollinger Band, Moving Average
and Relative Strength Index", Journal of Finance Issues.
doi:10.58886/jfi.v20i1.3218

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Decide on the last
   session of each month.
2. For each member with at least 252 sessions of history, compute the standard
   deviation of daily returns over the last 252 sessions.
3. Select the top 10% of members by this volatility (at least 20 names,
   rounded up). N is the number selected.
4. For each selected stock, compute the simple 200-session moving average of
   closes, including the decision-date close.
5. Each stock whose close is above its 200-day average gets a long weight of
   1/N. Every other stock gets weight 0. The remainder stays in cash, earning
   nothing.
6. No shorts and no leverage. Total weight is at most 1. The strategy is
   expected to be partly in cash, roughly 30-50% of slots in weak markets.
7. Weights are recomputed at each month-end, and trades execute at the next
   session's close.

Implementation notes
* "252 sessions of history" is read as 252 daily returns, i.e. the last 253
  closes must all be present (no NaN) and positive. Stocks without them are
  ineligible and are not counted in the 10%.
* Volatility is the sample standard deviation (ddof=1) of simple daily returns.
* N = max(20, ceil(10% of eligible members)). If fewer than 20 members are
  eligible, the strategy holds cash.
* Ties in volatility are broken by ticker (alphabetical) so the result is
  deterministic.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest close there.
* lookback = 300 sessions covers the 253 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
SMA_WINDOW = 200
TOP_FRACTION = 0.10
MIN_NAMES = 20


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(VOL_WINDOW + 1):]
        if len(window) < VOL_WINDOW + 1:
            return {}

        # Eligible: full history of 253 positive, non-NaN closes.
        complete = window.notna().all() & (window > 0).all()
        eligible = window.loc[:, complete]
        if eligible.shape[1] < MIN_NAMES:
            return {}

        rets = eligible.pct_change().iloc[1:]
        vol = rets.std(ddof=1)
        vol = vol[vol.notna()]
        if len(vol) < MIN_NAMES:
            return {}

        n = max(MIN_NAMES, math.ceil(TOP_FRACTION * len(vol)))
        n = min(n, len(vol))

        # Sort by volatility descending, ties broken by ticker ascending.
        ranked = vol.sort_index().sort_values(ascending=False, kind="mergesort")
        selected = list(ranked.index[:n])

        sel_prices = eligible[selected]
        sma = sel_prices.iloc[-SMA_WINDOW:].mean()
        close = sel_prices.iloc[-1]

        w = 1.0 / n
        return {str(t): w for t in selected if float(close[t]) > float(sma[t])}
