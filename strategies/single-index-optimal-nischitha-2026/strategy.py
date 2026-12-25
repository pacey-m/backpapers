"""Single Index Model cut-off portfolio on S&P 500 stocks.

Paper: Nischitha, S. and Manoj Kumara, N. V. (2026), "Risk-Return Analysis for
Constructing an Optimal Portfolio of Indian Energy, Pharmaceutical and Utility
Stocks: An Application of Sharpe's Single Index Model", Zenodo.
doi:10.5281/zenodo.25564389

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. Take the last 13 month-end
   adjusted closes, including the decision date's close, and compute 12 simple
   monthly returns for SPY and for each current S&P 500 member.
2. Only members with all 13 month-end closes are eligible.
3. The monthly risk-free rate Rf is the latest available ^IRX close on or before
   the decision date, divided by 100 and then by 12.
4. Let the market variance be the sample variance (ddof=1) of SPY's 12 monthly
   returns. For each eligible stock, compute: mean monthly return R
   (arithmetic); beta = sample covariance with SPY / market variance; residual
   variance = sample variance (ddof=1) of (stock return - alpha - beta x SPY
   return).
5. Keep only stocks with beta > 0, mean return R > Rf and residual variance > 0.
6. Rank the remaining stocks by (R - Rf) / beta, highest first.
7. Going down the ranking, compute for each position i:
   C_i = market variance x sum_{j<=i}[(R_j - Rf) x beta_j / resvar_j]
         / (1 + market variance x sum_{j<=i}[beta_j^2 / resvar_j]).
8. The cut-off C* is C_i at the last ranked stock whose (R_i - Rf) / beta_i is
   greater than C_i. Select that stock and every stock ranked above it.
9. For each selected stock, Z_i = (beta_i / resvar_i) x ((R_i - Rf) / beta_i - C*).
   Its weight is Z_i / sum of all Z. No short selling.
10. Cap each stock at 10%. Redistribute the excess over the uncapped selected
    stocks in proportion to their weights, repeating until no weight exceeds
    10%. If fewer than 10 stocks are selected, each is held at no more than 10%
    and the rest stays in cash.
11. If no stock qualifies, hold cash. SPY and ^IRX always have zero weight.

Implementation notes
* A month-end close is the close on the last session of a calendar month in the
  window. Nothing is forward-filled, so a stock with no price on any of the 13
  month-end sessions is dropped. The decision date's close is the last row.
  (The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for it.)
* alpha = mean stock return - beta x mean SPY return.
* Ties in the ranking are broken by ticker name.
* Rule 10 with fewer than 10 selected stocks: redistribution continues until
  every selected stock is at 10%, and the remainder is cash.
* If SPY lacks any of the 13 closes, ^IRX has no value in the window, or the
  market variance is zero, the portfolio is all cash.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RATE = "^IRX"
MONTH_ENDS = 13
CAP = 0.10
TOLERANCE = 1e-12


def _cap_weights(z: pd.Series) -> pd.Series:
    """Weights proportional to z, capped at CAP with the excess redistributed."""
    weights = z / z.sum()
    capped = pd.Series(False, index=z.index)
    while bool((weights > CAP + TOLERANCE).any()):
        capped = capped | (weights > CAP + TOLERANCE)
        free = ~capped
        remaining = 1.0 - CAP * int(capped.sum())
        scaled = z * (remaining / z[free].sum()) if bool(free.any()) else z
        weights = scaled.where(free, CAP)
    return weights.clip(lower=0.0, upper=CAP)


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^IRX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or RATE not in prices.columns:
            return {}
        rate = prices[RATE].dropna()
        if rate.empty:
            return {}
        rf = float(rate.iloc[-1]) / 100.0 / 12.0

        months = prices.index.to_period("M")
        closes = prices.loc[~months.duplicated(keep="last")].iloc[-MONTH_ENDS:]
        if len(closes) < MONTH_ENDS or bool(closes[MARKET].isna().any()):
            return {}

        members = sorted(t for t in prices.columns if t not in (MARKET, RATE))
        eligible = [t for t in members if bool(closes[t].notna().all())]
        if not eligible:
            return {}

        market = (closes[MARKET] / closes[MARKET].shift(1) - 1.0).iloc[1:]
        stocks = (closes[eligible] / closes[eligible].shift(1) - 1.0).iloc[1:]

        market_var = float(market.var(ddof=1))
        if not market_var > 0.0:
            return {}

        mean = stocks.mean()
        market_dev = market - market.mean()
        covariance = (stocks - mean).mul(market_dev, axis=0).sum() / (len(stocks) - 1)
        beta = covariance / market_var
        alpha = mean - beta * market.mean()
        fitted = np.outer(market.to_numpy(), beta.to_numpy())
        residual_var = (stocks - alpha - fitted).var(ddof=1)

        keep = (beta > 0.0) & (mean > rf) & (residual_var > 0.0)
        if not bool(keep.any()):
            return {}

        # Index is in ticker order, so a stable sort breaks ties by ticker.
        ratio = ((mean[keep] - rf) / beta[keep]).sort_values(ascending=False, kind="stable")
        ranked = ratio.index
        excess = mean[ranked] - rf
        b = beta[ranked]
        rv = residual_var[ranked]

        numerator = market_var * (excess * b / rv).cumsum()
        denominator = 1.0 + market_var * (b ** 2 / rv).cumsum()
        cutoffs = numerator / denominator

        passing = np.flatnonzero((ratio > cutoffs).to_numpy())
        if passing.size == 0:
            return {}
        last = int(passing[-1])
        cutoff = float(cutoffs.iloc[last])

        selected = ranked[: last + 1]
        z = (b[selected] / rv[selected]) * (ratio[selected] - cutoff)
        z = z[z > 0.0]
        if z.empty:
            return {}

        capped = _cap_weights(z)
        return {t: float(w) for t, w in capped.items() if w > 0.0}
