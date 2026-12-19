"""Nearness to running high long-short (IPO anchoring proxy).

Paper: Sojitra, R. (2026), "Anchoring on the Post-Listing High: Evidence from
Indian IPOs, 2016-2026", SSRN working paper. doi:10.2139/ssrn.7799599

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. At each month-end (last session), for every member with at least 252
   sessions of history, compute nearness = close today / maximum close over
   the last 252 sessions (including today).
3. Rank members by nearness. Go long the top quintile (highest nearness) with
   equal weights summing to +0.5, and short the bottom quintile with equal
   weights summing to -0.5 (gross exposure 1.0).
4. Hold until the next month-end, then recompute. Members without enough
   history are excluded. Cash earns nothing.

Implementation notes
* The 252-session window is the last 252 rows of ``prices``, ending at and
  including the decision date. A member qualifies only if all 252 closes in
  that window are priced (non-NaN and positive); others are dropped.
* Quintile size k = floor(n / 5) for n qualifying members; longs get +0.5/k,
  shorts -0.5/k. If k is 0, the portfolio is flat.
* Ties in nearness (e.g. several stocks exactly at their high, nearness = 1)
  are broken deterministically by ticker in alphabetical order: stocks are
  sorted by ticker first, then by nearness descending with a stable sort, so
  among ties the alphabetically earlier tickers rank higher.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the same rule is applied on that date's close.
* lookback = 260 sessions, enough for the 252-session window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
QUANTILES = 5
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]
        priced = window.notna().all() & (window > 0).all()
        valid = window.columns[priced.to_numpy()]
        if len(valid) == 0:
            return {}

        sub = window[valid]
        nearness = sub.iloc[-1] / sub.max()
        nearness = nearness[np.isfinite(nearness.to_numpy())]

        k = math.floor(len(nearness) / QUANTILES)
        if k == 0:
            return {}

        ordered = nearness.sort_index().sort_values(ascending=False, kind="mergesort")
        longs = list(ordered.index[:k])
        shorts = list(ordered.index[-k:])

        w_long = SIDE_GROSS / k
        w_short = -SIDE_GROSS / k
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        for t in shorts:
            out[str(t)] = float(w_short)
        return out
