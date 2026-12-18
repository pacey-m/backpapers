"""Long-short 100-day channel midpoint breakout on S&P 500 stocks.

Paper: Szakmary, A. C. and Lancaster, M. C. (2015), "Trend-Following Trading
Strategies in U.S. Stocks: A Revisit", Financial Review. doi:10.1111/fire.12065

Rules (meta.json "rules"):
1. Decision at the last NYSE session of each month, using the adjusted daily
   closes of that day's S&P 500 members.
2. For each stock with at least 100 sessions of valid closes, compute the
   highest close H and the lowest close L over the last 100 sessions,
   including the decision day.
3. Compute the channel midpoint M = (H + L) / 2.
4. If the close is at or above M, the stock is a long. If the close is below
   M, it is a short.
5. Weights: longs share +50% of NAV equally (each +0.5/number of longs) and
   shorts share -50% equally (each -0.5/number of shorts), so gross exposure
   is 1 and net exposure is about 0.
6. If either side has no stocks, scale the other side to hold 0.5 gross only
   or stay in cash. Prefer cash, which is rarely binding.
7. Stocks with missing data are excluded. Positions are held until the next
   month-end rebalance.

Implementation notes
* The window is the last 100 rows of ``prices`` (decision day included). A
  stock is used only if all 100 closes in that window are present and finite;
  any column with a NaN in the window is dropped (rule 7).
* Rule 6 offers two readings; following its stated preference, if either the
  long or the short side is empty the portfolio goes entirely to cash.
* The engine's forced first decision is not a month-end; the same rule is
  applied to its latest close.
* Rebalancing monthly, the full target vector is returned every time; stocks
  that left the index are sold by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 100
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]
        values = window.to_numpy(dtype=float)
        valid = np.isfinite(values).all(axis=0)
        window = window.loc[:, valid]
        if window.shape[1] == 0:
            return {}

        high = window.max()
        low = window.min()
        mid = (high + low) / 2.0
        close = window.iloc[-1]

        longs = sorted(close.index[close >= mid])
        shorts = sorted(close.index[close < mid])
        if not longs or not shorts:
            return {}

        w_long = SIDE_GROSS / len(longs)
        w_short = -SIDE_GROSS / len(shorts)
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        out.update({str(t): float(w_short) for t in shorts})
        return out
