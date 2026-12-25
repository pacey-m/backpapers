"""Size effect: micro caps versus mega caps, beta-neutral.

Paper: Banz, R. W. (1981), "The relationship between return and market value of
common stocks", Journal of Financial Economics 9(1), 3-18.
doi:10.1016/0304-405x(81)90018-0

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Take the month-end adjusted closes of IWC, OEF and SPY, and compute the simple
   monthly returns of each over the last 24 completed months (25 month-end
   closes, including the current one).
3. For IWC and for OEF, estimate the market beta against SPY as the covariance of
   the ETF's monthly returns with SPY's monthly returns divided by the variance
   of SPY's monthly returns.
4. Compute the hedge ratio h = beta(IWC) / beta(OEF), limited to the range 0.5
   to 2.0.
5. Set the IWC weight to the smaller of 1.0 and 2 / (1 + h). Set the OEF weight
   to minus h times the IWC weight, so that estimated net beta is zero and gross
   exposure is at most 2.
6. SPY's weight is always 0.
7. If fewer than 25 month-end closes are available for any of the three ETFs,
   hold no position.
8. Capital not used by the positions stays in cash.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The decision date's close is the current month-end close. (The engine's
  one forced initial decision, two sessions before OOS_START, is not a month-end;
  there the latest close stands in for it.)
* Covariance and variance are sample estimates (same degrees of freedom) on the
  24 aligned monthly returns.
* No position is held if any value needed is missing, if SPY's variance is zero,
  or if beta(OEF) is zero or negative.
* lookback = 540 sessions always contains the 25 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMALL = "IWC"
LARGE = "OEF"
MARKET = "SPY"
MONTH_END_CLOSES = 25
MIN_HEDGE = 0.5
MAX_HEDGE = 2.0
MAX_SMALL_WEIGHT = 1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["IWC", "OEF", "SPY"]
    rebalance = "M"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SMALL: 0.0, LARGE: 0.0, MARKET: 0.0}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        window = month_end[[SMALL, LARGE, MARKET]].iloc[-MONTH_END_CLOSES:]
        if len(window) < MONTH_END_CLOSES or window.isna().any().any():
            return flat

        returns = (window / window.shift(1) - 1.0).iloc[1:]
        cov = returns.cov()
        market_var = float(cov.loc[MARKET, MARKET])
        if not market_var > 0.0:
            return flat

        beta_small = float(cov.loc[SMALL, MARKET]) / market_var
        beta_large = float(cov.loc[LARGE, MARKET]) / market_var
        if not (math.isfinite(beta_small) and math.isfinite(beta_large)) or beta_large <= 0.0:
            return flat

        hedge = min(max(beta_small / beta_large, MIN_HEDGE), MAX_HEDGE)
        small_weight = min(MAX_SMALL_WEIGHT, MAX_GROSS / (1.0 + hedge))
        # The second bound only absorbs floating-point rounding above the gross cap.
        large_short = min(hedge * small_weight, MAX_GROSS - small_weight)

        return {SMALL: small_weight, LARGE: -large_short, MARKET: 0.0}
