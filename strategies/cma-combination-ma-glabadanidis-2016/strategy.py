"""Combination of moving averages (CMA) on S&P 500 stocks.

Paper: Glabadanidis, P. (2016), "Timing the Market with a Combination of
Moving Averages", International Review of Finance. doi:10.1111/irfi.12107

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide daily at the close;
   trades execute at the next session's close.
2. For each stock, compute simple moving averages of daily adjusted closes over
   windows of 5, 10, 20, 50, 100 and 200 sessions, each including the current
   close.
3. For each window, the signal is 1 if the current close is above that window's
   moving average, otherwise 0. Skip stocks with fewer than 200 sessions of
   history.
4. The stock's CMA fraction f is the average of the six signals, so it is one
   of 0, 1/6, ..., 1.
5. Target weight of stock i = f_i / N, where N is the number of eligible stocks
   that day. All weights are long-only.
6. The residual (1 - sum of weights) stays in cash, which earns nothing. Gross
   exposure is at most 1.
7. Expected to be partially out of the market: average gross exposure is
   roughly 60-70%.

Implementation notes
* A stock is eligible when its last 200 closes (ending at and including the
  decision date) are all priced. N counts these eligible stocks, including
  those whose f is 0. Weights are f/N and are never re-normalised to sum to 1.
* "Above" is strict: a close equal to its moving average gives signal 0.
* The full target portfolio is returned every day (the rules give a daily
  target weight). The strategy keeps no state, so it cannot tell whether
  today's targets equal yesterday's; returning the targets each day also
  resets the drift of the holdings back to f/N, as the rules state.
* Stocks with f = 0 are left out of the returned dict (weight 0). Ineligible
  stocks also get weight 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOWS = (5, 10, 20, 50, 100, 200)
MIN_HISTORY = 200


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_HISTORY:
            return {}
        recent = prices.iloc[-MIN_HISTORY:]
        eligible = recent.columns[recent.notna().all()]
        n = len(eligible)
        if n == 0:
            return {}

        window = recent[eligible]
        close = window.iloc[-1]
        signals = pd.DataFrame(
            {w: (close > window.iloc[-w:].mean()).astype(float) for w in WINDOWS}
        )
        frac = signals.mean(axis=1)

        return {
            str(t): float(f) / n
            for t, f in frac.sort_index().items()
            if f > 0.0
        }
