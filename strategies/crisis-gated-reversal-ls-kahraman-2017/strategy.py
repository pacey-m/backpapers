"""Liquidity-provision reversal switched off in crises.

Paper: Kahraman, B. and Tookes, H. E. (2017), "Trader Leverage and Liquidity",
The Journal of Finance. doi:10.1111/jofi.12507

The paper is a study of Indian margin trading, not a trading rule. This is a
loose proxy: a weekly short-term reversal on S&P 500 stocks that stays flat
when the VIX signals a crisis.

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using the point-in-time
   list.
2. Decide on the last session of each week. The trade fills at the next
   session's close.
3. Crisis filter: if the ^VIX close on the decision date is above 30, set all
   weights to 0 (flat).
4. Otherwise compute each stock's simple return over the last 5 sessions (close
   at the decision date divided by the close 5 sessions earlier, minus 1). Skip
   stocks with missing prices.
5. Rank stocks by this return. Go long the bottom decile (the losers) with equal
   weights summing to +0.5. Go short the top decile (the winners) with equal
   weights summing to -0.5. Gross exposure is 1.0.
6. All other stocks get weight 0. ^VIX always gets weight 0.
7. The strategy is expected to be flat only in the rare high-VIX weeks, roughly
   10% of the time.

Implementation notes
* Stocks are every column of ``prices`` except "^VIX". A stock is skipped if
  its close on the decision date or 5 sessions earlier is missing, or if the
  return is not finite.
* Decile size is floor(n / 10), at least 1, where n is the number of stocks
  with a valid return. Losers and winners get the same number of names.
* Ties in the ranking are broken by ticker: stocks are sorted by ticker first
  and then by return with a stable sort.
* From the extraction notes: if ^VIX is missing on the decision date, its last
  available close in the window is used. If it has no close in the window, the
  strategy holds nothing. If fewer than 50 stocks have a valid return, the
  strategy also holds nothing. This guard covers broken data only and does not
  bind with about 500 members.
* The engine's forced first decision is not a week-end. The same rules apply
  there.
* lookback = 10 sessions. The 5-session return needs 6 rows.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
VIX_THRESHOLD = 30.0
RETURN_SESSIONS = 5
DECILE = 10
SIDE_WEIGHT = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "^VIX"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if VIX not in prices.columns or len(prices) < RETURN_SESSIONS + 1:
            return {}
        vix = prices[VIX].dropna()
        if vix.empty:
            return {}
        if float(vix.iloc[-1]) > VIX_THRESHOLD:
            return {}

        stocks = prices.drop(columns=[VIX])
        rets = stocks.iloc[-1] / stocks.iloc[-1 - RETURN_SESSIONS] - 1.0
        rets = rets[np.isfinite(rets.to_numpy(dtype=float))]
        n = len(rets)
        if n < MIN_STOCKS:
            return {}

        k = max(1, n // DECILE)
        ranked = rets.sort_index().sort_values(kind="mergesort")
        losers = ranked.index[:k]
        winners = ranked.index[-k:]

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = SIDE_WEIGHT / k
        for t in winners:
            out[str(t)] = -SIDE_WEIGHT / k
        return out
