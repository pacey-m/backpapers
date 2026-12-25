"""CAPM beta: long high-beta, short low-beta S&P 500 stocks.

Paper: Fama, E. F. and MacBeth, J. D. (1973), "Risk, Return, and Equilibrium:
Empirical Tests", Journal of Political Economy. doi:10.1086/260061

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. The universe is the S&P 500
   members on that date.
2. For each stock, take its adjusted close on the last session of each calendar
   month up to and including the decision date, and compute simple monthly
   returns from consecutive month-end closes.
3. The market return for each month is the equal-weighted average of that
   month's returns over all current members that have a return for the month.
4. Use the most recent 24 monthly returns, or all available if there are fewer.
   A stock is eligible only if it has at least 20 monthly returns in that window
   and a price on the decision date.
5. Estimate each eligible stock's beta as the slope of an ordinary least-squares
   regression with intercept of its monthly returns on the market's monthly
   returns, using the months where the stock has a return.
6. Rank eligible stocks by beta. Let n be 10% of the number of eligible stocks,
   rounded down.
7. Go long the n highest-beta stocks in equal weights totalling +50% of NAV, and
   short the n lowest-beta stocks in equal weights totalling -50% of NAV.
8. All other stocks have zero weight. If fewer than 50 stocks are eligible, hold
   nothing.

Implementation notes
* lookback = 500 sessions, about the most the index price history (from 2016)
  allows. This is slightly short of two full years, so the window usually holds
  23 monthly returns (sometimes 24); rule 4's "all available" then applies.
* A month-end close is the value in the month's last row. Nothing is
  forward-filled, so a return is missing if either month-end close is missing.
* The engine's forced initial decision is not a month-end; there the latest close
  stands in for the current month-end close.
* Equal betas are ordered by ticker name (ascending) before picking both tails.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BETA_MONTHS = 24
MIN_MONTHS = 20
MIN_ELIGIBLE = 50
TAIL_DIVISOR = 10  # n = 10% of the eligible stocks, rounded down
SIDE_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:].iloc[-BETA_MONTHS:]

        market = returns.mean(axis=1)
        has_return = returns.notna()
        # The market return, kept only in the months where each stock has a return.
        market_by_stock = pd.DataFrame(
            np.where(has_return, market.to_numpy()[:, None], np.nan),
            index=returns.index,
            columns=returns.columns,
        )
        x = market_by_stock - market_by_stock.mean()
        y = returns - returns.mean()
        beta = (x * y).sum() / (x ** 2).sum()

        eligible = (
            (has_return.sum() >= MIN_MONTHS)
            & prices.iloc[-1].notna()
            & np.isfinite(beta)
        )
        ranked = beta[eligible].sort_index().sort_values(kind="stable")
        if len(ranked) < MIN_ELIGIBLE:
            return {}

        n = len(ranked) // TAIL_DIVISOR
        weight = SIDE_WEIGHT / n
        targets = {ticker: -weight for ticker in ranked.index[:n]}
        targets.update({ticker: weight for ticker in ranked.index[-n:]})
        return targets
