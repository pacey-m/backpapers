"""India ETF cross-sectional momentum (long-short).

Paper: Bhaskar A V and Tandan, P. (2025), "A Study of Anomalies on Indian Stock
Market", International Journal of Science Architecture Technology and
Environment. doi:10.63680/g0plkjhhf86554s49

Rules (meta.json "rules"):
1. At each month-end, compute each ETF's total return over the last 126
   sessions (about 6 months) from adjusted closes.
2. Rank the 5 ETFs by that return.
3. Go long the top 2 ETFs at +0.4 each and short the bottom 2 ETFs at -0.4
   each. The middle ETF gets weight 0. Gross exposure is 1.6.
4. Hold until the next month-end rebalance. If fewer than 5 ETFs have full
   history, do not trade.

Implementation notes
* The 126-session total return is close[t] / close[t-126] - 1 on adjusted
  closes, so it needs 127 rows. lookback = 130 leaves a small margin.
* An ETF counts as having "full history" when it has no NaN in the last 127
  closes and both endpoint prices are positive. If fewer than 5 ETFs qualify,
  "do not trade" is read as returning None, so existing positions are kept
  unchanged. The extraction notes suggested holding no position instead; the
  rules' wording takes precedence. The engine never passes a missing price, so
  this case should not occur in practice.
* Ties in the ranking are broken deterministically by ticker name.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. The same rule is applied there to the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126
N_LONG = 2
N_SHORT = 2
LEG_WEIGHT = 0.4
REQUIRED = 5


class Strategy(BaseStrategy):
    universe = ["INDA", "SMIN", "EPI", "INDY", "FLIN"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < FORMATION + 1:
            return None
        window = prices.iloc[-(FORMATION + 1):]

        returns: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            col = window[t]
            if col.isna().any():
                continue
            start, end = float(col.iloc[0]), float(col.iloc[-1])
            if start <= 0.0 or end <= 0.0:
                continue
            r = end / start - 1.0
            if math.isfinite(r):
                returns[t] = r

        if len(returns) < REQUIRED:
            return None

        ranked = sorted(returns, key=lambda t: (-returns[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_LONG]:
            out[t] = LEG_WEIGHT
        for t in ranked[-N_SHORT:]:
            out[t] = -LEG_WEIGHT
        return out
