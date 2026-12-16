"""Correlation-regime diversification switch.

Paper: Singh, K. (2026), "What Didn't Work: An Autopsy of 34 Systematic
Trading Strategies", SSRN working paper. doi:10.2139/ssrn.7788018

Rules (meta.json "rules"):
1. Decide on the last session of each week using daily adjusted closes of SPY,
   EFA, TLT, IEF, GLD, DBC and VNQ.
2. Compute daily simple returns. For each session t, compute the average of all
   21 pairwise Pearson correlations of the 7 return series over the trailing 60
   sessions. Call this series avgcorr.
3. Calm regime: avgcorr on the decision date is at or below the median of
   avgcorr over the trailing 252 sessions (including the decision date).
4. If calm, hold equal weights of 1/7 in each of the 7 ETFs (fully invested,
   long only).
5. If not calm (high-correlation regime), hold 100% cash (all weights 0). Cash
   earns nothing.
6. Expected to be out of the market roughly half the time.
7. Trades execute at the next session's close per the engine.

Implementation notes
* avgcorr at session s uses the 60 daily returns ending at s. The 252-session
  median needs avgcorr for the decision date and the 251 sessions before it, so
  60 + 251 = 311 returns (312 closes) are required; lookback = 320.
* If there is not enough history, or the decision-date avgcorr is undefined,
  the strategy holds cash (all weights 0).
* A pairwise correlation that is undefined (e.g. a zero-variance window) is
  ignored when averaging the 21 pairs (NaN-ignoring mean); a session with no
  defined pair is ignored when taking the median.
* The equal-weight portfolio is reset to exactly 1/7 each at every weekly
  decision while calm (the rules state the target weights, not a hold rule).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CORR_WINDOW = 60
MEDIAN_WINDOW = 252
TICKERS = ["SPY", "EFA", "TLT", "IEF", "GLD", "DBC", "VNQ"]


def _avg_corr(window: np.ndarray) -> float:
    """Mean of the off-diagonal (upper-triangle) Pearson correlations."""
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = np.corrcoef(window, rowvar=False)
    iu = np.triu_indices(corr.shape[0], k=1)
    pairs = corr[iu]
    pairs = pairs[np.isfinite(pairs)]
    if pairs.size == 0:
        return float("nan")
    return float(pairs.mean())


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "W"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        returns = prices[self.universe].pct_change().iloc[1:].to_numpy(dtype=float)
        needed = CORR_WINDOW + MEDIAN_WINDOW - 1
        if returns.shape[0] < needed or not np.isfinite(returns[-needed:]).all():
            return cash

        n = returns.shape[0]
        avgcorr = np.array([
            _avg_corr(returns[end - CORR_WINDOW:end])
            for end in range(n - MEDIAN_WINDOW + 1, n + 1)
        ])
        today = avgcorr[-1]
        valid = avgcorr[np.isfinite(avgcorr)]
        if not np.isfinite(today) or valid.size == 0:
            return cash

        if today <= float(np.median(valid)):
            w = 1.0 / len(self.universe)
            return {t: w for t in self.universe}
        return cash
