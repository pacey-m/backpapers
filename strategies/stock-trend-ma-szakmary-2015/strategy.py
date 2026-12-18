"""Individual-stock moving-average trend following (long/short).

Paper: Szakmary, A. C. and Lancaster, M. C. (2015), "Trend-Following Trading
Strategies in U.S. Stocks: A Revisit", Financial Review. doi:10.1111/fire.12065

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using adjusted daily closes.
2. Rebalance at the last session of each month.
3. For each stock with at least 200 sessions of history, compute the 20-session
   simple moving average and the 200-session simple moving average of closes
   (including the decision-date close).
4. Signal = +1 if the 20-day average is above the 200-day average, otherwise -1.
5. Longs: all stocks with signal +1, sharing 50% of NAV equally. Shorts: all
   stocks with signal -1, sharing -50% of NAV equally. If one side is empty,
   that side's weight is 0 (stay in cash).
6. Gross exposure is therefore at most 1.0. Hold until the next month-end, then
   recompute.

Implementation notes
* "At least 200 sessions of history" is read as: the stock has a valid (non-NaN)
  close on each of the last 200 rows of the window, decision date included.
  Stocks with any NaN in those 200 rows are skipped (no position).
* A 20-day average exactly equal to the 200-day average gets signal -1
  ("otherwise").
* Columns come from ``prices`` (point-in-time members); no tickers are
  hard-coded. No ranking is involved, so there are no ties to break.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_MA = 20
LONG_MA = 200
LONG_BOOK = 0.50
SHORT_BOOK = -0.50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 220

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_MA:
            return {}
        window = prices.iloc[-LONG_MA:]
        valid = window.columns[window.notna().all(axis=0)]
        if len(valid) == 0:
            return {}
        window = window[valid]

        sma_long = window.mean()
        sma_short = window.iloc[-SHORT_MA:].mean()

        longs = sorted(str(t) for t in valid[(sma_short > sma_long).to_numpy()])
        shorts = sorted(str(t) for t in valid[~(sma_short > sma_long).to_numpy()])

        out: dict[str, float] = {}
        if longs:
            w = LONG_BOOK / len(longs)
            for t in longs:
                out[t] = float(w)
        if shorts:
            w = SHORT_BOOK / len(shorts)
            for t in shorts:
                out[t] = float(w)
        return out
