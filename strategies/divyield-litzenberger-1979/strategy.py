"""Dividend yield premium: high-yield minus low-yield equities.

Paper: Litzenberger, R. H. and Ramaswamy, K. (1979), "The effect of personal
taxes and dividends on capital asset prices", Journal of Financial Economics
7(2), 163-195. doi:10.1016/0304-405x(79)90012-6

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using adjusted closes up to and
   including that day.
2. Long leg: DVY, VYM and SDY in equal proportions. Short leg: QQQ and IWF in
   equal proportions. SPY is a signal only and its weight is always 0.
3. Compute daily simple returns over the last 252 sessions (253 closes). The
   daily return of each leg is the equal-weighted average of the daily returns
   of its ETFs.
4. Estimate each leg's market beta as the covariance of its daily returns with
   SPY's daily returns divided by the variance of SPY's daily returns, over
   those 252 sessions. Call them bL (long leg) and bS (short leg).
5. Set the long leg's total weight to L = 2 * bS / (bL + bS) and the short leg's
   total absolute weight to S = 2 * bL / (bL + bS). This gives gross exposure of
   2 and an estimated net market beta of zero.
6. Each of DVY, VYM and SDY gets weight +L/3. Each of QQQ and IWF gets weight
   -S/2.
7. If fewer than 253 closes are available for any instrument, or either beta is
   zero or negative, use L = 1 and S = 1.
8. Positions are held until the next month-end. Uninvested cash earns nothing.

Implementation notes
* The six price series are aligned on common dates (rows with any missing value
  are dropped) before returns are computed.
* A zero SPY variance or an undefined beta is treated like a non-positive beta
  (L = S = 1).
* All weights are multiplied by 0.999999 so that floating-point rounding cannot
  push gross exposure above the limit of 2.
* The engine's one forced initial decision before the reporting start need not
  be a month-end; the same calculation is applied there.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = ["DVY", "VYM", "SDY"]
SHORT_LEG = ["QQQ", "IWF"]
MARKET = "SPY"
RETURN_SESSIONS = 252
GROSS = 2.0
FALLBACK_LEG = 1.0
ROUNDING_GUARD = 0.999999


class Strategy(BaseStrategy):
    universe = ["DVY", "VYM", "SDY", "QQQ", "IWF", "SPY"]
    rebalance = "M"
    lookback = RETURN_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        long_total, short_total = self._leg_totals(prices)
        target = {t: long_total / len(LONG_LEG) * ROUNDING_GUARD for t in LONG_LEG}
        target.update({t: -short_total / len(SHORT_LEG) * ROUNDING_GUARD for t in SHORT_LEG})
        target[MARKET] = 0.0
        return target

    def _leg_totals(self, prices: pd.DataFrame) -> tuple[float, float]:
        """Total long weight L and total absolute short weight S."""
        fallback = (FALLBACK_LEG, FALLBACK_LEG)
        closes = prices[self.universe].dropna()
        if len(closes) < RETURN_SESSIONS + 1:
            return fallback

        returns = closes.iloc[-(RETURN_SESSIONS + 1):].pct_change().iloc[1:]
        market = returns[MARKET]
        market_var = float(market.var())
        if not market_var > 0.0:
            return fallback

        beta_long = float(returns[LONG_LEG].mean(axis=1).cov(market)) / market_var
        beta_short = float(returns[SHORT_LEG].mean(axis=1).cov(market)) / market_var
        if not (beta_long > 0.0 and beta_short > 0.0):
            return fallback

        total_beta = beta_long + beta_short
        return GROSS * beta_short / total_beta, GROSS * beta_long / total_beta
