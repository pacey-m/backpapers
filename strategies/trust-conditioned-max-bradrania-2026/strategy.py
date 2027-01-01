"""Lottery-stock (MAX) decile spread.

Paper: Bradrania, R. and Gao, Y. (2026), "Trust and lottery-related anomalies",
International Review of Economics & Finance. doi:10.1016/j.iref.2026.106078

Rules (meta.json "rules"):
1. Universe: on the last session of each month, take every S&P 500 member on
   that date that has a close on that date and at least one daily return in the
   month just ended. No price, size or further history filter is applied.
2. Signal (MAX): for each stock, the largest simple close-to-close daily return
   among all sessions of the calendar month just ended. The first session's
   return is measured from the previous month's last close.
3. Rank the eligible stocks by MAX from lowest to highest and split them into 10
   groups of as near equal size as possible (ties broken by ticker, our choice).
   Decile 1 has the lowest MAX and decile 10 the highest.
4. Positions: buy every stock in decile 1 in equal weights totalling +100% of
   NAV, and short every stock in decile 10 in equal weights totalling -100% of
   NAV. All other stocks get zero weight.
5. Form the portfolios anew every month and hold them until the next month-end
   rebalance.

Implementation notes
* The "month just ended" is the calendar month of the decision date. (At the
  engine's one forced initial decision, which is not a month-end, this is the
  month to date.)
* Daily returns are not forward-filled: a return exists only if both that
  session's close and the previous session's close exist.
* lookback = 30 sessions always covers a full month plus the previous month's
  last close.
* Groups come from numpy.array_split, so when the count is not a multiple of 10
  the lower deciles hold one extra stock.
* Each leg is shrunk by a negligible factor so that floating-point rounding
  cannot push gross exposure above 2.
* With fewer than 10 eligible stocks, nothing is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = 10
LEG_GROSS = 1.0
ROUNDING_GUARD = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices / prices.shift(1) - 1.0
        in_month = (prices.index.year == ctx.date.year) & (prices.index.month == ctx.date.month)
        max_return = returns.loc[in_month].max()

        eligible = max_return[prices.iloc[-1].notna() & max_return.notna()]
        if len(eligible) < GROUPS:
            return {}

        # Sort by ticker first, then stably by MAX, so ties are broken by ticker.
        ranked = eligible.sort_index().sort_values(kind="stable")
        deciles = np.array_split(ranked.index.to_numpy(), GROUPS)
        low, high = deciles[0], deciles[-1]

        long_weight = LEG_GROSS / len(low) * ROUNDING_GUARD
        short_weight = -LEG_GROSS / len(high) * ROUNDING_GUARD
        target = {str(ticker): float(long_weight) for ticker in low}
        target.update({str(ticker): float(short_weight) for ticker in high})
        return target
