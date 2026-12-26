"""Contrarian rotation across four large US sectors.

Paper: Korsos, L. F. (2026), "The Dirichlet Portfolio Model: Uncovering the
Hidden Composition of Hedge Fund Portfolios", arXiv:2612.37082.
doi:10.48550/arxiv.2612.37082

Rules (meta.json "rules"):
1. The universe is the four sector ETFs XLK, XLF, XLV and XLE.
2. At each daily close, compute for each ETF R_i, the sum of its last 30 daily
   simple returns of adjusted closes, including the return ending at that close
   (31 closes are needed).
3. Compute R_m, the equal-weighted average of the four R_i, and each ETF's raw
   tilt as -(R_i - R_m), so laggards are positive and leaders negative.
4. Divide every raw tilt by the sum of the four absolute raw tilts. The absolute
   weights then add to 1, with 0.5 long and 0.5 short, and the net exposure is
   zero.
5. If the sum of absolute raw tilts is zero, or any of the four ETFs lacks the
   required history, set all weights to zero.
6. Rebalance to these target weights every session. Trades execute at the next
   session's close. The rest of the capital stays in cash.

Implementation notes
* R_i is the arithmetic sum of the 30 daily returns, not the compounded 30-day
  return.
* "Required history" means 31 non-missing closes for all four ETFs.
* A sum of absolute tilts below 1e-12 counts as zero.
* Full target weights are returned on every call, including the first. The
  next-close execution is handled by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_WINDOW = 30
CLOSES_NEEDED = RETURN_WINDOW + 1
ZERO_TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = ["XLK", "XLF", "XLV", "XLE"]
    rebalance = "D"
    lookback = CLOSES_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        closes = prices[self.universe].iloc[-CLOSES_NEEDED:]
        if len(closes) < CLOSES_NEEDED or bool(closes.isna().any().any()):
            return flat

        returns = closes.pct_change().iloc[1:]
        summed = returns.sum(skipna=False)
        tilt = -(summed - summed.mean(skipna=False))
        total = float(tilt.abs().sum(skipna=False))
        if not np.isfinite(total) or total < ZERO_TOLERANCE:
            return flat

        return {t: float(tilt[t] / total) for t in self.universe}
