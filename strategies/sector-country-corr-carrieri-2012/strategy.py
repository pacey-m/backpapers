"""Sector versus country rotation on relative correlations.

Paper: Carrieri, F., Errunza, V. R. and Sarkissian, S. (2012), "The Dynamics of
Geographic versus Sectoral Diversification: Is There a Link to the Real
Economy?", Quarterly Journal of Finance. doi:10.1142/s201013921250019x

Rules (meta.json "rules"):
1. Country group: EWA, EWO, EWK, EWC, EWQ, EWG, EWI, EWJ, EWN, EWP, EWD, EWL,
   EWU. Sector group: IXC, IXG, IXJ, IXN, IXP, KXI, RXI, EXI, MXI, JXI. SPY
   represents the US market and is never traded (weight 0).
2. Use daily simple returns from adjusted closes. Decide on the last session of
   each month.
3. For a given date, compute each ETF's exponentially weighted correlation with
   SPY over the most recent 252 daily returns ending on that date. The
   observation k sessions before the date has weight 0.97^k (k = 0 for the date
   itself), with weights normalised to sum to 1. Means, variances and the
   covariance all use these weights.
4. D = (simple average of the 13 country correlations) minus (simple average of
   the 10 sector correlations).
5. Compute D at the current month-end and at each of the 11 preceding
   month-ends, then take the simple average of these 12 values.
6. If the current D is above its 12-month average (countries have become
   relatively more correlated with the US, so sectors diversify better), hold
   the sector group long with total weight +0.95 (+0.095 each) and the country
   group short with total weight -0.95 (-0.95/13 each).
7. Otherwise, hold the country group long with total weight +0.95 (+0.95/13
   each) and the sector group short with total weight -0.95 (-0.095 each).
8. Rebalance to these target weights every month-end. If there is not enough
   history to compute all 12 values of D, hold no positions. The rest of the
   capital stays in cash.

Implementation notes
* A month-end is the last session of each calendar month in the window. The
  decision date is the last row, so it is the first of the 12 values. (On the
  engine's forced initial decision, which is not a month-end, the latest close
  stands in for the current month-end.)
* If SPY or any traded ETF lacks a full 252-return window at any of the 12
  month-ends, or a correlation is undefined, all weights are zero.
* "Above" is strict: D equal to its average takes the rule 7 side.
* lookback = 520 sessions covers 11 earlier month-ends plus 253 prices.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
COUNTRIES = [
    "EWA", "EWO", "EWK", "EWC", "EWQ", "EWG", "EWI",
    "EWJ", "EWN", "EWP", "EWD", "EWL", "EWU",
]
SECTORS = ["IXC", "IXG", "IXJ", "IXN", "IXP", "KXI", "RXI", "EXI", "MXI", "JXI"]
CORR_WINDOW = 252
DECAY = 0.97
D_MONTHS = 12
GROUP_WEIGHT = 0.95


def _correlation_gap(window: np.ndarray) -> float:
    """D for one window of returns: columns are SPY, then countries, then sectors."""
    age = np.arange(len(window) - 1, -1, -1)
    w = DECAY ** age
    w = w / w.sum()
    demeaned = window - w @ window
    variance = w @ (demeaned ** 2)
    if np.any(variance <= 0.0):
        return float("nan")
    covariance = w @ (demeaned * demeaned[:, [0]])
    corr = covariance / np.sqrt(variance * variance[0])
    n_countries = len(COUNTRIES)
    country_corr = corr[1:1 + n_countries]
    sector_corr = corr[1 + n_countries:]
    return float(country_corr.mean() - sector_corr.mean())


class Strategy(BaseStrategy):
    universe = [MARKET] + COUNTRIES + SECTORS
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        returns = prices[self.universe].pct_change().to_numpy()
        months = prices.index.to_period("M")
        month_ends = np.flatnonzero(~months.duplicated(keep="last"))
        if len(month_ends) < D_MONTHS:
            return flat

        gaps = []
        for end in month_ends[-D_MONTHS:]:
            start = end - CORR_WINDOW + 1
            # Row 0 has no return, so a full window starts at row 1 or later.
            if start < 1:
                return flat
            window = returns[start:end + 1]
            if not np.isfinite(window).all():
                return flat
            gap = _correlation_gap(window)
            if not np.isfinite(gap):
                return flat
            gaps.append(gap)

        sectors_long = gaps[-1] > float(np.mean(gaps))
        sign = 1.0 if sectors_long else -1.0

        target = dict(flat)
        for t in SECTORS:
            target[t] = sign * GROUP_WEIGHT / len(SECTORS)
        for t in COUNTRIES:
            target[t] = -sign * GROUP_WEIGHT / len(COUNTRIES)
        return target
