"""One-month short-term reversal on S&P 500 members (decile long-short).

Paper: Eom, C. (2026), "Cross-Sectional Momentum and Idiosyncratic Momentum:
Different Portfolios, Same Phenomenon", SSRN working paper.
doi:10.2139/ssrn.7766358

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month (the decision date).
2. The universe is the S&P 500 members on the decision date. Keep only stocks
   that have a valid adjusted close both on the decision date and on the last
   session of the previous month.
3. Signal: the one-month total return, equal to the adjusted close on the
   decision date divided by the adjusted close on the previous month's last
   session, minus 1.
4. Rank the eligible stocks by this return. The bottom decile (the lowest 10%,
   rounded down to an integer count with a minimum of 1) is the long leg. The
   top decile (same count) is the short leg.
5. Weights: each long stock gets +1.0 / N_long and each short stock gets
   -1.0 / N_short. The portfolio is dollar-neutral with gross exposure 2.0.
   Every other stock has weight 0.
6. Hold the positions until the next month-end rebalance, then repeat the
   procedure. There is no stop-loss and no intra-month trading.

Implementation notes
* The columns of ``prices`` are the index members on the decision date, so
  membership is point in time.
* The previous month's last session is the last row of the window whose
  calendar month differs from the decision date's month. lookback = 30
  sessions always contains it (a month has at most 23 sessions).
* A "valid" close is a finite, strictly positive price.
* Ties in the ranking are broken by ticker (alphabetical) using a stable sort.
* If no previous month-end is in the window or fewer than 20 stocks are
  eligible, the strategy holds nothing (returns ``{}``).
* The engine's forced first decision is not a month-end; there the latest
  close stands in for the decision-date close, measured against the previous
  calendar month's last session.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DECILE = 0.10
MIN_ELIGIBLE = 20
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        prev_rows = np.flatnonzero(periods != periods[-1])
        if len(prev_rows) == 0:
            return {}
        prev_close = prices.iloc[prev_rows[-1]]
        close = prices.iloc[-1]

        valid = (
            np.isfinite(close) & np.isfinite(prev_close)
            & (close > 0) & (prev_close > 0)
        )
        ret = (close[valid] / prev_close[valid] - 1.0).astype(float)
        if len(ret) < MIN_ELIGIBLE:
            return {}

        n = max(1, int(math.floor(len(ret) * DECILE)))
        ranked = ret.sort_index().sort_values(kind="mergesort")
        losers = list(ranked.index[:n])
        winners = list(ranked.index[-n:])

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = LEG_GROSS / n
        for t in winners:
            out[str(t)] = -LEG_GROSS / n
        return out
