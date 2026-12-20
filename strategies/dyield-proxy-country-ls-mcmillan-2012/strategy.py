"""Country ETF long-short on a dividend-yield proxy.

Paper: McMillan, D. G. and Wohar, M. E. (2012), "A Panel Analysis of the Stock
Return-Dividend Yield Relation: Predicting Returns and Dividend Growth",
Manchester School. doi:10.1111/j.1467-9957.2011.02281.x

Rules (meta.json "rules"):
1. Universe: SPY, EWJ, EWU, EWG, EWC, EWQ, EWA, EWL.
2. At each month-end (last session of the month), compute for each ETF the
   yield proxy = -ln(P_t / mean(P over the last 500 sessions)), using adjusted
   closes. Skip an ETF if it has fewer than 500 sessions of history.
3. Rank the ETFs by the proxy. A higher proxy means price is cheap against its
   history, which stands in for a high dividend yield.
4. Go long the top 3 at weight +1/3 each and short the bottom 3 at weight -1/3
   each. The middle 2 get weight 0. Gross exposure is 2 and net exposure is 0.
5. Hold until the next month-end, then re-sort. Trades execute at the next
   session's close.

Implementation notes
* The 500-session window includes the decision day's close (the last row of
  ``prices``). An ETF is eligible only if all 500 closes in the window are
  priced and positive.
* If fewer than 6 ETFs are eligible, the portfolio holds cash (extraction note).
  With 6 or 7 eligible, the top 3 are long, the bottom 3 short, and the rest 0.
* Ties in the proxy are broken by ticker name (alphabetical), so the result is
  deterministic.
* The engine's one forced initial decision is not a month-end; the latest close
  stands in for the month-end close there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
N_LONG = 3
N_SHORT = 3
LEG_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EWJ", "EWU", "EWG", "EWC", "EWQ", "EWA", "EWL"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]

        proxy: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            col = window[t].to_numpy(dtype=float)
            if np.isnan(col).any() or (col <= 0.0).any():
                continue
            value = -math.log(col[-1] / float(col.mean()))
            if math.isfinite(value):
                proxy[t] = value

        if len(proxy) < N_LONG + N_SHORT:
            return {}

        ranked = sorted(proxy, key=lambda t: (-proxy[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_LONG]:
            out[t] = LEG_WEIGHT
        for t in ranked[-N_SHORT:]:
            out[t] = -LEG_WEIGHT
        return out
