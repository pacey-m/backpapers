"""Weekly short-term reversal long-short on S&P 500 stocks.

Paper: Liu, P. and Zheng, Y. (2026), "Do Candlestick Charts Suffice? The
Incremental Economic Value of Technical Indicators in Stock Return Prediction",
International Review of Economics & Finance 112, 106009.
doi:10.1016/j.iref.2026.106009 (only the paper's traditional weekly short-term
reversal benchmark, WSTR, is tested here).

Rules (meta.json "rules"):
1. Decision date: the last session of each week. Universe: the S&P 500 members
   on that date, using their adjusted daily closes.
2. Signal: for each stock, the 5-session return P_t / P_{t-5} - 1, where t is
   the decision date. Exclude stocks without 6 valid closes.
3. Rank stocks by the signal. Long the 10% with the lowest past return
   (losers). Short the 10% with the highest past return (winners).
4. Weights: equal weight within each leg. The long leg totals +0.5 and the
   short leg totals -0.5, so gross exposure is 1.0 and the portfolio is roughly
   dollar-neutral. Use floor(10% of N) names per leg, with a minimum of 5.
5. Hold until the next weekly decision date, then re-form the portfolio from
   scratch. Trades fill at the next session's close under the engine's
   standard cost.

Implementation notes
* "6 valid closes" is read as: the last 6 rows of the window (t-5 .. t) are all
  present, finite and positive for that stock. N is the number of such stocks.
* Ties in the signal are broken deterministically by ticker (ascending).
* Guard from the extraction step: if fewer than 50 stocks have a valid signal,
  hold nothing (empty target). With ~500 S&P 500 members this never binds; it
  only prevents degenerate or overlapping legs.
* The engine's forced first decision is not a week-end; the same rule applies
  there using the latest close as P_t.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 5
TAIL_FRACTION = 0.10
MIN_PER_LEG = 5
LEG_WEIGHT = 0.5
MIN_VALID_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HORIZON + 1:
            return {}
        window = prices.iloc[-(HORIZON + 1):]
        values = window.to_numpy(dtype=float)
        valid = np.isfinite(values).all(axis=0) & (values > 0.0).all(axis=0)
        if not valid.any():
            return {}

        p_now = window.iloc[-1][valid]
        p_then = window.iloc[0][valid]
        signal = (p_now / p_then - 1.0).sort_index()
        signal = signal[np.isfinite(signal.to_numpy(dtype=float))]

        n = len(signal)
        if n < MIN_VALID_STOCKS:
            return {}
        k = max(MIN_PER_LEG, int(math.floor(TAIL_FRACTION * n)))

        losers = signal.sort_values(ascending=True, kind="mergesort").index[:k]
        winners = signal.sort_values(ascending=False, kind="mergesort").index[:k]

        w_long = LEG_WEIGHT / k
        w_short = -LEG_WEIGHT / k
        target: dict[str, float] = {str(t): float(w_long) for t in losers}
        for t in winners:
            target[str(t)] = float(w_short)
        return target
