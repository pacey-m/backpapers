"""Left-tail risk (expected shortfall) long-short on S&P 500 stocks.

Paper: Chen, C., Zhu, Z., Wang, H. and Zhang, Z. (2026), "Left-Tail Risk and
Individual Stock Expected Cross-Sectional Returns: Evidence from China",
Emerging Markets Finance and Trade. doi:10.1080/1540496x.2026.2777597

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date, using adjusted
   daily closes.
2. At each month-end compute each stock's simple daily returns over the last
   252 sessions (about 12 months); require at least 240 valid returns,
   otherwise skip the stock.
3. Left-tail risk score = expected shortfall: the negative of the average of
   the lowest 5% of daily returns in the window (the 13 lowest of 252 returns,
   or the equivalent count). Higher score means more tail risk.
4. Rank stocks by score. Long the 20% with the lowest score, equal weighted,
   total long weight 1.0. Short the 20% with the highest score, equal
   weighted, total short weight 1.0. Gross exposure 2.0.
5. Hold until the next month-end, then recompute and rebalance fully. Trades
   execute at the next session's close.

Implementation notes
* Returns are p_t / p_{t-1} - 1 over the last 253 rows (252 returns); a return
  is valid only when both closes are priced. NaN returns are dropped.
* Tail count k = max(1, round(0.05 * n)) with n the number of valid returns,
  rounding halves up (n = 250 gives 13; n = 252 gives 13).
* Each leg holds floor(N / 5) stocks, N = stocks with a valid score. If fewer
  than 25 stocks have a valid score, the portfolio is flat.
* Ties in the score are broken by ticker (alphabetical) for determinism.
* Weights are scaled by (1 - 1e-9) so floating-point rounding can never push
  gross exposure above the 2.0 cap; the difference is negligible.
* The forced first decision (not a month-end) applies the same rule to the
  latest window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_VALID = 240
TAIL = 0.05
LEG_FRACTION = 0.20
MIN_STOCKS = 25
SAFETY = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]

        scores: dict[str, float] = {}
        for ticker in rets.columns:
            r = rets[ticker].to_numpy(dtype=float)
            r = r[np.isfinite(r)]
            n = r.size
            if n < MIN_VALID:
                continue
            k = max(1, int(math.floor(n / 20.0 + 0.5)))
            es = -float(np.sort(r)[:k].mean())
            if math.isfinite(es):
                scores[str(ticker)] = es

        if len(scores) < MIN_STOCKS:
            return {}

        ranked = sorted(scores.items(), key=lambda item: (item[1], item[0]))
        n_leg = int(math.floor(len(ranked) * LEG_FRACTION))
        if n_leg < 1:
            return {}

        w = SAFETY / n_leg
        out: dict[str, float] = {}
        for ticker, _ in ranked[:n_leg]:
            out[ticker] = float(w)
        for ticker, _ in ranked[-n_leg:]:
            out[ticker] = float(-w)
        return out
