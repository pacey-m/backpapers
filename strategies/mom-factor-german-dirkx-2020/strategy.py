"""Winners-minus-losers momentum factor (German six-factor paper), on S&P 500 stocks.

Paper: Dirkx, P. and Peter, F. J. (2020), "The Fama-French Five-Factor Model
Plus Momentum: Evidence for the German Market", Schmalenbach Business Review
72, 661-684. doi:10.1007/s41464-020-00105-y

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decision date: last session of each month.
3. Signal: for each stock, the return from the close about 252 sessions before
   the decision date to the close about 21 sessions before it (the 12-month
   return skipping the latest month). Drop stocks with missing prices over the
   window.
4. Rank stocks on the signal. Go long the top 30% and short the bottom 30%,
   equal-weighted within each leg.
5. Long leg totals +0.5 of NAV and short leg totals -0.5 of NAV (gross
   exposure 1.0). The middle 40% gets zero weight.
6. Hold until the next month-end, then recompute.

Implementation notes
* The signal is close[t-21] / close[t-252] - 1, where t is the decision date
  (the last row of ``prices``). This needs 253 rows; lookback = 260.
* "Missing prices over the window" is read as: any NaN in the 253 closes from
  t-252 to t. Such stocks are dropped, as are stocks with a non-positive start
  price.
* Each leg holds floor(30% of the valid stocks). Ties are broken by ticker
  (stable sort on the alphabetically sorted signal).
* Guard from the extraction notes: if fewer than 50 stocks have a valid signal
  (or a leg would be empty), hold cash. With the S&P 500 this should not fire.
* The engine's forced first decision is not a month-end; the same rule applies
  to whatever the latest close is.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 252   # sessions before t
FORMATION_END = 21      # sessions before t (skip the latest month)
LEG_FRACTION = 0.30
LEG_GROSS = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rows = FORMATION_START + 1
        if len(prices) < rows:
            return {}
        window = prices.iloc[-rows:]
        complete = window.columns[window.notna().all(axis=0).to_numpy()]
        start = window[complete].iloc[0]
        end = window[complete].iloc[-1 - FORMATION_END]
        start = start[start > 0.0]
        signal = (end[start.index] / start - 1.0).replace([np.inf, -np.inf], np.nan).dropna()

        n = len(signal)
        k = int(math.floor(LEG_FRACTION * n))
        if n < MIN_STOCKS or k < 1:
            return {}

        ranked = signal.sort_index().sort_values(ascending=False, kind="mergesort")
        winners = ranked.index[:k]
        losers = ranked.index[-k:]

        w_long = LEG_GROSS / k
        w_short = -LEG_GROSS / k
        out: dict[str, float] = {str(t): float(w_long) for t in winners}
        out.update({str(t): float(w_short) for t in losers})
        return out
