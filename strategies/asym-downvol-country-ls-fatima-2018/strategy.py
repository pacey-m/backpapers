"""Asymmetric downside-volatility country ETF long-short.

Paper: Fatima, A., Rashid, A. and Khan, A. (2018), "Asymmetric impact of shocks
on Islamic stock indices: a cross country analysis", Journal of Islamic
Marketing. doi:10.1108/jima-04-2017-0043

Rules (meta.json "rules"):
1. Universe: the 14 country ETFs listed in the instruments field. Decide at the
   last session of each week.
2. For each ETF compute daily simple returns over the last 60 sessions.
3. Asymmetric volatility proxy: sqrt of the mean over the 60 sessions of
   (r^2 * w), where w = 2.0 if r < 0 and w = 1.0 if r >= 0. This mimics the
   leverage effect, where negative shocks weigh more.
4. Rank ETFs by this proxy. Go long the 4 ETFs with the lowest value, each at
   +0.25 weight. Go short the 4 ETFs with the highest value, each at -0.25
   weight. All other ETFs get 0. Gross exposure is 2.0 and net exposure is 0.
5. Hold the weights until the next weekly decision and then recompute.

Implementation notes
* The 60 returns come from the last 61 closes in the window (lookback = 70).
* Following the extraction notes, an ETF without 61 valid closes in the window
  is skipped, and if fewer than 8 ETFs are valid the strategy returns None
  (no change). The engine guarantees full price history, so this is only a
  defensive guard and should not fire in practice.
* Ties in the proxy are broken deterministically by ticker name.
* The engine's forced first decision is not a week-end; the rule is applied
  there unchanged.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 60
DOWN_WEIGHT = 2.0
UP_WEIGHT = 1.0
N_LEG = 4
LEG_WEIGHT = 0.25
MIN_VALID = 2 * N_LEG


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWA", "EWC", "EWY", "EWT",
        "EWH", "EWS", "EWM", "EWZ", "EZA", "TUR", "EWW",
    ]
    rebalance = "W"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices.iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1:
            return None

        proxy: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            closes = window[t].to_numpy(dtype=float)
            if not np.all(np.isfinite(closes)) or np.any(closes <= 0.0):
                continue
            r = closes[1:] / closes[:-1] - 1.0
            w = np.where(r < 0.0, DOWN_WEIGHT, UP_WEIGHT)
            proxy[t] = float(np.sqrt(np.mean(r * r * w)))

        if len(proxy) < MIN_VALID:
            return None

        ranked = sorted(proxy, key=lambda t: (proxy[t], t))
        longs = set(ranked[:N_LEG])
        shorts = set(ranked[-N_LEG:])

        out: dict[str, float] = {}
        for t in self.universe:
            if t in longs:
                out[t] = LEG_WEIGHT
            elif t in shorts:
                out[t] = -LEG_WEIGHT
            else:
                out[t] = 0.0
        return out
