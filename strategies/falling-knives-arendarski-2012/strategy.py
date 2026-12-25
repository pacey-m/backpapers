"""Buying falling knives (deep two-year losers), price screen only.

Paper: Arendarski, P. (2012), "Tactical allocation in falling stocks: Combining
momentum and solvency ratio signals", University of Warsaw, Faculty of Economic
Sciences Working Papers No. 1/2012 (67).
http://www.wne.uw.edu.pl/inf/wyd/WP/WNE_WP67.pdf

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted daily closes up to
   and including that date.
2. Universe: the S&P 500 members on the decision date that have a valid close
   both on that date and 500 sessions earlier.
3. For each stock compute its 500-session return: the decision date's close
   divided by the close 500 sessions earlier, minus 1. Compute the same
   500-session return for SPY.
4. A stock qualifies if its return minus SPY's return is -0.50 or lower (it
   trails SPY by at least 50 percentage points).
5. Hold all qualifying stocks long in equal weights, each weight being the
   smaller of 1/N and 10%, where N is the number of qualifying stocks.
6. Any capital left over (fewer than 10 qualifying stocks, or none) stays in
   cash. SPY always has weight 0. There are no short positions or leverage.
7. Positions are held until the next month-end, when the screen is run again and
   the portfolio is reset to the new weights.

Implementation notes
* A 500-session return needs 501 closes: the last row is compared with the row
  500 positions before it. With less history, nothing is held.
* A valid close is a finite, positive price. Missing closes are not filled.
* If SPY's return cannot be computed, nothing is held.
* SPY is only the benchmark: it is left out of the returned weights (weight 0).
* The full target is returned every month, so stocks that no longer qualify are
  sold. The engine's forced initial decision, which is not a month-end, runs the
  same screen.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_SESSIONS = 500
MAX_RELATIVE_RETURN = -0.50
MAX_STOCK_WEIGHT = 0.10
BENCHMARK = "SPY"


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = RETURN_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < RETURN_SESSIONS + 1 or BENCHMARK not in prices.columns:
            return {}

        latest = prices.iloc[-1]
        earlier = prices.iloc[-1 - RETURN_SESSIONS]
        valid = np.isfinite(latest) & np.isfinite(earlier) & (latest > 0) & (earlier > 0)
        returns = latest[valid] / earlier[valid] - 1.0
        if BENCHMARK not in returns.index:
            return {}

        relative = returns.drop(BENCHMARK) - returns[BENCHMARK]
        picks = sorted(relative[relative <= MAX_RELATIVE_RETURN].index)
        if not picks:
            return {}

        weight = min(1.0 / len(picks), MAX_STOCK_WEIGHT)
        return {ticker: float(weight) for ticker in picks}
