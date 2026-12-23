"""One-day mean reversion on US indices and sector ETFs.

Paper: Davidovic, M. and McCleary, J. (2025), "News Sentiment and Stock Market
Dynamics: A Machine Learning Investigation", Journal of Risk and Financial
Management 18(8), 412. doi:10.3390/jrfm18080412

Rules (meta.json "rules"):
1. Universe: SPY, DIA, IWM, XLB, XLF, XLE, XLI, XLK. Decisions are made daily
   at each session close.
2. For each ETF compute the 1-day return: close(t) / close(t-1) - 1.
3. If the return is below 0, the target weight is +1/8 (long). If the return is
   above 0, the target weight is -1/8 (short). If the return is exactly 0, the
   weight is 0.
4. Total gross exposure is therefore at most 100% of NAV, and the portfolio is
   mostly market-neutral on days when the ETFs move in different directions.
   On days when all ETFs move in the same direction it becomes a net bet
   against the market.
5. Positions are re-set every day, so each position is held for one day; the
   engine fills at the next session's close, which is the paper's
   close-to-close holding.
6. No stops or leverage. Cash earns nothing.

Implementation notes
* Only the paper's price-based 1-day reversal test is implemented (the
  sentiment model needs headline data).
* Weights are recomputed and re-sent every session (rule 5), so drifted
  positions are reset to exactly +/-1/8 each day.
* A NaN return (or fewer than 2 closes) gives weight 0 for that ETF.
* lookback = 5 sessions; only the last two closes are used.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 8.0


class Strategy(BaseStrategy):
    universe = ["SPY", "DIA", "IWM", "XLB", "XLF", "XLE", "XLI", "XLK"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < 2:
            return {t: 0.0 for t in self.universe}
        last = prices.iloc[-1]
        prev = prices.iloc[-2]
        out: dict[str, float] = {}
        for t in self.universe:
            c1 = float(last[t])
            c0 = float(prev[t])
            if not (math.isfinite(c1) and math.isfinite(c0)) or c0 == 0.0:
                out[t] = 0.0
                continue
            ret = c1 / c0 - 1.0
            if ret < 0.0:
                out[t] = SLICE
            elif ret > 0.0:
                out[t] = -SLICE
            else:
                out[t] = 0.0
        return out
