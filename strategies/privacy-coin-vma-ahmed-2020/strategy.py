"""20-day moving average timing on privacy coins.

Paper: Ahmed, S., Grobys, K. and Sapkota, N. (2020), "Profitability of technical
trading rules among cryptocurrencies with privacy function", Finance Research
Letters. doi:10.1016/j.frl.2020.101495

Rules (meta.json "rules"):
1. The universe is six privacy coins: DASH, BCN, XMR, CLOAK, NAV and XVG (all
   against USD). The list is fixed; it is the part of the authors' ten coins,
   chosen from market values at the start of 2016, for which we have price
   history.
2. Every day, at the daily close, compute for each coin the short average, which
   is the natural log of that day's close, and the long average, which is the
   simple mean of the natural log closes of the last 20 days, including that day
   (our reading of the formula).
3. A coin is held long while its short average is above its long average (buy
   signal). It is sold to cash when the short average is equal to or below the
   long average. The rule is expected to leave a given coin in cash about half
   of the time.
4. The portfolio is split into equal slices, one per coin that has a price on
   the day and at least 20 daily closes (our choice for missing data). A coin
   with a buy signal holds its slice; the slice of a coin without one stays in
   cash and is not given to other coins.
5. Positions are long or cash only: no short selling, no leverage, no stops and
   no other filters.

Implementation notes
* A valid close is finite and positive. A coin is eligible if it has a valid
  close on the decision date and at least 20 valid closes in the window. The
  long average uses its last 20 valid closes, today's included, so a missing
  day is skipped rather than filled.
* lookback = 40 days leaves room for up to 20 missing days in the window. A coin
  with more gaps than that is ineligible until enough closes are available.
* "Short above long" is computed as mean(ln close_t - ln close_i) > 0. This is
  the same comparison, but an unchanged (stale) price gives exactly zero, so a
  tie is not turned into a buy signal by rounding.
* The signal is a state, not a crossing event. Full target weights are returned
  every day, which restores the equal slices daily.
* A ticker absent from the data is treated as ineligible.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WINDOW = 20


class Strategy(BaseStrategy):
    universe = ["DASH-USD", "BCN-USD", "XMR-USD", "CLOAK-USD", "NAV-USD", "XVG-USD"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signals: dict[str, bool] = {}
        for ticker in self.universe:
            if ticker not in prices.columns:
                continue
            closes = prices[ticker].to_numpy(dtype=float)
            valid = np.isfinite(closes) & (closes > 0.0)
            if not valid[-1] or int(valid.sum()) < LONG_WINDOW:
                continue
            logs = np.log(closes[valid][-LONG_WINDOW:])
            signals[ticker] = bool(np.mean(logs[-1] - logs) > 0.0)

        target = {ticker: 0.0 for ticker in self.universe}
        for ticker, buy in signals.items():
            if buy:
                target[ticker] = 1.0 / len(signals)
        return target
