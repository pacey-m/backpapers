"""Liquidity provision factor: weekly contrarian long-short (short-term reversal).

Paper: Jame, R. E. (2018), "Liquidity Provision and the Cross Section of Hedge
Fund Returns", Management Science. doi:10.1287/mnsc.2016.2687

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time).
2. Decision date: the last session of each week. Signal: each stock's simple
   close-to-close return over the last 5 sessions, up to and including the
   decision date.
3. Drop stocks with missing prices in the lookback window.
4. Rank the remaining stocks by the 5-session return. Go long the quintile with
   the lowest returns (losers), equal-weighted, with a total long weight of +1.0.
5. Go short the quintile with the highest returns (winners), equal-weighted,
   with a total short weight of -1.0.
6. Gross exposure is 2.0 and net exposure is 0. All other stocks get weight 0.
   Hold until the next weekly rebalance, when all weights are recomputed.

Implementation notes
* The 5-session return is close[t] / close[t-5] - 1, so the lookback window is
  the last 6 closes (lookback = 6). A stock with any NaN in those 6 rows is
  dropped, as is one whose return is not finite (e.g. a zero price).
* Quintile size k = floor(n / 5), at least 1; each long gets +1/k and each short
  -1/k. If fewer than 20 stocks are valid, no positions are held.
* Ties in the ranking are broken deterministically by ticker (ascending).
* The engine's forced first decision is not a week-end; the same rule applies
  there using the 5 sessions ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RET_SESSIONS = 5
QUANTILES = 5
MIN_STOCKS = 20
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = RET_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < RET_SESSIONS + 1:
            return {}
        window = prices.iloc[-(RET_SESSIONS + 1):]
        window = window.loc[:, window.notna().all(axis=0)]
        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ret = ret[np.isfinite(ret.to_numpy(dtype=float))]
        n = len(ret)
        if n < MIN_STOCKS:
            return {}

        # Deterministic ranking: by return, ties broken by ticker.
        ranked = ret.sort_index().sort_values(kind="mergesort")
        k = max(n // QUANTILES, 1)
        losers = list(ranked.index[:k])
        winners = list(ranked.index[-k:])

        w = LEG_WEIGHT / k
        out: dict[str, float] = {str(t): float(w) for t in losers}
        for t in winners:
            out[str(t)] = float(-w)
        return out
