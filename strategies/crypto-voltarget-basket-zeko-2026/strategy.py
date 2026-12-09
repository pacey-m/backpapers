"""Volatility-targeted equal-weight crypto basket.

Paper: Zeko, V. (2026), "Building the Bar Before the Model: A Pre-Registered
Evaluation of a Retail Crypto Strategy", Zenodo. doi:10.5281/zenodo.24807842

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD,
   TRX-USD, LINK-USD, DOGE-USD on the 24/7 crypto calendar (every UTC day is a
   session).
2. Rebalance on the last session of each week.
3. Eligible coins on a rebalance date are those with a valid close on that date
   and on each of the previous 30 sessions (31 closes in total).
4. Basket return series: for each of the last 30 sessions, the simple daily
   return of the equal-weight basket is the average of the eligible coins'
   simple daily close-to-close returns.
5. Realised volatility = sample standard deviation of those 30 basket daily
   returns, times sqrt(365).
6. Exposure = min(0.50 / realised volatility, 1.0). The target volatility is 50%
   a year, and exposure never exceeds 100% of NAV, so there is no leverage.
7. Each eligible coin gets weight exposure / number of eligible coins;
   ineligible coins get weight 0.
8. The remaining 1 - exposure of NAV stays in cash, which earns nothing.
9. Long-only; no short positions.

Implementation notes
* "Valid close" is read as a finite, strictly positive close. The 31 closes are
  the last 31 rows of ``prices`` (decision date included), so lookback = 31.
* Daily returns are pct_change on closes; the basket return of a day is the plain
  cross-sectional mean of the eligible coins' returns (no weight drift within the
  window).
* If fewer than 2 coins are eligible, or the realised volatility is zero or not
  finite, all weights are 0 (from the extraction step's notes).
* Weekly rebalancing: on the crypto calendar the week ends on Sunday. The engine's
  forced first decision is not necessarily a Sunday; the same rule applies there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 30            # daily returns in the volatility estimate
TARGET_VOL = 0.50      # annualised volatility target
MAX_EXPOSURE = 1.0     # no leverage
ANNUALISATION = 365.0  # crypto trades every calendar day
MIN_COINS = 2


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD",
        "ADA-USD", "XLM-USD", "TRX-USD", "LINK-USD", "DOGE-USD",
    ]
    rebalance = "W"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zeros = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW + 1:
            return zeros

        window = prices.iloc[-(WINDOW + 1):]
        values = window.to_numpy(dtype=float)
        valid = np.isfinite(values) & (values > 0.0)
        eligible = [c for c, ok in zip(window.columns, valid.all(axis=0)) if ok and c in self.universe]
        if len(eligible) < MIN_COINS:
            return zeros

        returns = window[eligible].pct_change().iloc[1:]
        basket = returns.mean(axis=1)
        vol = float(basket.std(ddof=1)) * math.sqrt(ANNUALISATION)
        if not math.isfinite(vol) or vol <= 0.0:
            return zeros

        exposure = min(TARGET_VOL / vol, MAX_EXPOSURE)
        each = float(exposure / len(eligible))
        return {t: (each if t in eligible else 0.0) for t in self.universe}
