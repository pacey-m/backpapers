"""Extreme-past-return momentum long-short on the S&P 500.

Paper: Bandarchuk, P. and Hilscher, J. (2012), "Sources of Momentum Profits:
Evidence on the Irrelevance of Characteristics", Review of Finance.
doi:10.1093/rof/rfr036

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the current S&P 500 members.
2. For each stock with at least 253 sessions of price history, compute the
   formation return as close(t-21)/close(t-252) - 1. This is roughly 12 months,
   skipping the most recent month.
3. Rank stocks by this return. Go long the top 5% (extreme winners) and short
   the bottom 5% (extreme losers).
4. Weights are equal within each leg: long legs sum to +1.0 and short legs sum
   to -1.0, for gross exposure of 2.0 and net exposure of 0.
5. Hold until the next month-end rebalance, when the portfolio is fully
   re-formed. Stocks that drop out of the index or lack data are dropped
   before ranking.

Implementation notes
* lookback = 253 rows: row -1 is t, row -22 is close(t-21) and row -253 is
  close(t-252). A stock is valid only if it has no NaN (and no non-positive
  price) anywhere in the 253-row window, so it has the full history required.
* Leg size is floor(5% of valid stocks), at least 1 name per leg.
* If fewer than 40 stocks are valid (or the window is shorter than 253 rows),
  the decision is skipped: ``None`` keeps current positions unchanged.
* Ties are broken deterministically by ticker (stable sort on a
  ticker-sorted series).
* The engine's forced initial decision is not a month-end; the same rule is
  applied there using its latest close as t.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 252  # close(t-252)
SKIP = 21              # close(t-21)
HISTORY = FORMATION_START + 1
TAIL = 0.05
MIN_STOCKS = 40
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < HISTORY:
            return None
        window = prices.iloc[-HISTORY:]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return None

        ret = window.iloc[-1 - SKIP] / window.iloc[-1 - FORMATION_START] - 1.0
        ret = ret[ret.notna() & ret.apply(math.isfinite)]
        if len(ret) < MIN_STOCKS:
            return None

        ranked = ret.sort_index().sort_values(kind="mergesort")
        n = max(1, int(math.floor(TAIL * len(ranked))))
        shorts = list(ranked.index[:n])
        longs = list(ranked.index[-n:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LEG_GROSS / n
        for t in shorts:
            out[str(t)] = -LEG_GROSS / n
        return out
