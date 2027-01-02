"""Five-day cross-sectional reversal in S&P 500 stocks.

Paper: Chen, Y., Kelly, B. T. and Xiu, D. (2026), "Expected Returns and Large
Language Models". doi:10.2139/ssrn.4416687

Rules (meta.json "rules"):
1. Universe: on each decision date, the S&P 500 members of that date that have a
   valid adjusted close both on that date and five sessions earlier.
2. Signal: at every session's close, compute each stock's cumulative return over
   the past five sessions, as the adjusted close today divided by the adjusted
   close five sessions earlier, minus 1 (the exact window endpoints are our
   choice).
3. Rank the stocks on this return and form quintiles, each holding floor(N/5)
   names out of N eligible stocks (rounding is our choice). Go long the quintile
   with the lowest returns (recent losers) and short the quintile with the highest
   returns (recent winners); all other stocks get zero weight.
4. Weight equally within each side: every long gets +1/n and every short -1/n,
   where n is the number of names per quintile, giving 100% long, 100% short and
   zero net exposure.
5. Rebalance every session: new targets from the latest five-day returns replace
   the old ones each day, so positions are held for one day unless the stock is
   selected again. Orders fill at the next session's close.

Implementation notes
* A valid close is a positive, finite number. Missing prices are not
  forward-filled, and only the two endpoints of the window are required.
* Equal returns are ordered by ticker (alphabetically), so the ranking is
  deterministic.
* A full set of targets is returned every session (never "no change"); stocks
  left out get weight 0.
* From the extraction notes, not in meta.rules: with fewer than 50 eligible
  stocks the portfolio is all cash.
* Each weight is shrunk by one part in a billion so that floating-point rounding
  cannot push gross exposure above the limit of 2.0.
* The next-session execution in rule 5 is handled by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_SESSIONS = 5
QUANTILES = 5
MIN_ELIGIBLE = 50
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = RETURN_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) <= RETURN_SESSIONS:
            return {}

        close = prices.iloc[-1]
        past = prices.iloc[-1 - RETURN_SESSIONS]
        returns = close / past - 1.0
        returns = returns[(close > 0) & (past > 0) & np.isfinite(returns)]
        if len(returns) < MIN_ELIGIBLE:
            return {}

        # Order by ticker first; the stable sort then breaks ties by ticker.
        ranked = returns.sort_index().sort_values(kind="stable")
        n = len(ranked) // QUANTILES
        size = ROUNDING_GUARD / n

        targets = {ticker: float(size) for ticker in ranked.index[:n]}
        targets.update({ticker: float(-size) for ticker in ranked.index[-n:]})
        return targets
