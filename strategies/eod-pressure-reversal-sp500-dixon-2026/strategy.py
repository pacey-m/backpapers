"""Liquidity-provision reversal on S&P 500 stocks (daily-close proxy).

Paper: Dixon, S. and Zeng, Q. (2026), "Image-Based Return Predictability and
Liquidity Provision", SSRN working paper 7790918. doi:10.2139/ssrn.7790918

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using the adjusted
   daily closes provided.
2. Rebalance on the last session of each week.
3. Signal: for each stock, compute the one-day return of the decision day
   (close on the decision day divided by the previous session's close,
   minus 1) plus 0.5 times the return of the four sessions before that day.
   Equivalently, use a mildly weighted short-term return. Drop stocks with
   missing data over the last 6 sessions.
4. Rank stocks by the signal. Go long the lowest 10% (biggest decliners) with
   equal weights summing to +0.5 of NAV. Go short the highest 10% (biggest
   risers) with equal weights summing to -0.5 of NAV.
5. Gross exposure is 1.0 and net exposure is about 0. Hold until the next
   weekly rebalance, then recompute all weights.
6. Trades fill at the next session's close under the engine's standard
   execution.

Implementation notes
* With closes P_t (decision day) back to P_{t-5}, the signal is
  (P_t / P_{t-1} - 1) + 0.5 * (P_{t-1} / P_{t-5} - 1). A stock needs all six
  closes (finite and positive); otherwise it is dropped.
* Decile size: n = floor(10% of the valid stocks), the same n on each side.
  Ties in the signal are broken by ticker (stocks sorted alphabetically, then
  a stable sort on the signal). If n is 0 the portfolio is flat.
* The extraction step suggested going flat below 50 valid stocks; the rules do
  not say so, so it is not applied (with ~500 members it never binds anyway).
* Every weekly decision returns the full target portfolio, so stocks no longer
  in either decile are closed. The engine's forced first decision (not a
  week-end) is treated like any other decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 6           # closes P_{t-5} .. P_t
PRIOR_WEIGHT = 0.5   # weight on the four-session return before the decision day
DECILE = 0.10
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] == 0:
            return {}

        p_t = window.iloc[-1]
        p_t1 = window.iloc[-2]
        p_t5 = window.iloc[0]
        signal = (p_t / p_t1 - 1.0) + PRIOR_WEIGHT * (p_t1 / p_t5 - 1.0)
        signal = signal[np.isfinite(signal.to_numpy(dtype=float))]

        n = int(math.floor(DECILE * len(signal)))
        if n == 0:
            return {}

        ranked = signal.sort_index().sort_values(kind="mergesort")
        longs = list(ranked.index[:n])
        shorts = list(ranked.index[-n:])

        w_long = SIDE_GROSS / n
        w_short = -SIDE_GROSS / n
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        for t in shorts:
            out[str(t)] = float(w_short)
        return out
