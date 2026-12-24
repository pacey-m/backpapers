"""Short recent run-up stocks, hedged with SPY (finfluencer pick profile).

Paper: Gerritsen, D. F. and de Regt, A. (2025), "Influencers and Consumer
Financial Decision-Making", International Journal of Consumer Studies.
doi:10.1111/ijcs.70037

Rules (meta.json "rules"):
1. Decide at each month-end (last session of the month). Use only stocks that
   are S&P 500 members on that date and have a full price history for the
   lookback.
2. Compute each stock's return over the last 63 sessions (about 3 months),
   ending on the decision date.
3. Rank stocks by this return. Short the top decile (highest 10% of returns),
   equal-weighted, with a total short weight of -0.5 (each stock gets -0.5
   divided by the number of shorted stocks).
4. Hold a long SPY position of +0.5 as the market hedge. Gross exposure is 1.0.
5. Rebalance fully to these target weights at each month-end. All other stocks
   have zero weight. The trade executes at the next session's close, as the
   engine does by default.

Implementation notes
* lookback = 64 rows: 64 closes give the 63-session return. A stock is
  eligible only if all 64 closes in the window are present and positive
  ("full price history for the lookback").
* SPY is the hedge leg only and is never ranked; every other column of
  ``prices`` is an index member on the decision date.
* Top decile = floor(N / 10) of the N eligible stocks, with at least 10 names
  shorted (extraction-step note). Ties in return are broken by ticker
  (alphabetical) so the selection is deterministic.
* If fewer than 50 stocks are eligible, or SPY has no price, the decision is
  skipped (return None: current positions are kept unchanged).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as the decision-date close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
RET_WINDOW = 63
DECILE = 0.10
MIN_SHORTS = 10
MIN_ELIGIBLE = 50
SHORT_TOTAL = -0.5
HEDGE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = RET_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if HEDGE not in prices.columns or len(prices) < RET_WINDOW + 1:
            return None
        spy_close = prices[HEDGE].iloc[-1]
        if not np.isfinite(spy_close) or spy_close <= 0:
            return None

        window = prices.iloc[-(RET_WINDOW + 1):].drop(columns=[HEDGE])
        full = window.notna().all() & (window > 0).all()
        eligible = window.loc[:, full]
        n = eligible.shape[1]
        if n < MIN_ELIGIBLE:
            return None

        ret = (eligible.iloc[-1] / eligible.iloc[0] - 1.0).to_numpy(dtype=float)
        tickers = np.array([str(c) for c in eligible.columns])
        order = np.lexsort((tickers, -ret))  # highest return first, ties by ticker
        n_short = min(n, max(MIN_SHORTS, int(n * DECILE)))
        shorts = tickers[order[:n_short]]

        w = SHORT_TOTAL / n_short
        out: dict[str, float] = {str(t): float(w) for t in shorts}
        out[HEDGE] = float(HEDGE_WEIGHT)
        return out
