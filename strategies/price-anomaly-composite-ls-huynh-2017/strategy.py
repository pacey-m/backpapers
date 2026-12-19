"""Price-based anomaly composite long-short (momentum + low volatility).

Paper: Huynh, T. (2017), "Explaining Anomalies in Australia with a Five-factor
Asset Pricing Model", International Review of Finance. doi:10.1111/irfi.12125

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the adjusted closes of that
   day's S&P 500 members. Drop stocks with fewer than 253 sessions of history.
2. Momentum score = close at t-21 sessions divided by close at t-252 sessions,
   minus 1. This is the 12-1 month return, which skips the most recent month.
3. Volatility score = standard deviation of daily returns over the last 126
   sessions.
4. Rank all eligible stocks cross-sectionally on the momentum score (higher =
   better) and on the volatility score (lower = better). Composite = average of
   the two ranks.
5. Go long the top quintile by composite, equal-weighted, with total long
   exposure of +0.5 of NAV.
6. Go short the bottom quintile by composite, equal-weighted, with total short
   exposure of -0.5 of NAV. Gross exposure is 1.0.
7. All other stocks get weight 0. Rebalance fully each month-end.

Implementation notes
* Row -1 is t, so "close at t-21" is row -22 and "close at t-252" is row -253.
* Eligible = a stock with a valid (non-NaN, positive) close on each of the last
  253 sessions, and finite momentum and volatility scores.
* Volatility is the sample standard deviation (ddof=1) of the 126 daily simple
  returns from the last 127 closes.
* Ranks use rank(pct=True) (ties averaged); the volatility rank is descending,
  so the lowest-volatility stock gets the highest rank.
* Quintile size = floor(n / 5) for n eligible stocks. If fewer than 50 stocks
  are eligible, hold no positions. Ties in the composite are broken by ticker
  (alphabetical) so the result is deterministic.
* The engine's forced first decision (not a month-end) uses the same rules.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253
SKIP = 21
MOM_LAG = 252
VOL_WINDOW = 126
MIN_STOCKS = 50
LONG_TOTAL = 0.5
SHORT_TOTAL = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        valid = (window.notna() & (window > 0)).all()
        px = window.loc[:, valid]
        if px.shape[1] < MIN_STOCKS:
            return {}

        momentum = px.iloc[-1 - SKIP] / px.iloc[-1 - MOM_LAG] - 1.0
        returns = px.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        vol = returns.std(ddof=1)

        scores = pd.DataFrame({"mom": momentum, "vol": vol})
        scores = scores.replace([np.inf, -np.inf], np.nan).dropna()
        n = len(scores)
        if n < MIN_STOCKS:
            return {}

        mom_rank = scores["mom"].rank(pct=True)
        vol_rank = scores["vol"].rank(pct=True, ascending=False)
        table = pd.DataFrame(
            {"comp": (mom_rank + vol_rank) / 2.0, "ticker": scores.index.astype(str)},
            index=scores.index,
        )

        k = int(math.floor(n / 5))
        if k <= 0:
            return {}
        top = table.sort_values(["comp", "ticker"], ascending=[False, True]).index[:k]
        bottom = table.sort_values(["comp", "ticker"], ascending=[True, True]).index[:k]

        out: dict[str, float] = {}
        for t in top:
            out[str(t)] = LONG_TOTAL / k
        for t in bottom:
            out[str(t)] = -SHORT_TOTAL / k
        return out
