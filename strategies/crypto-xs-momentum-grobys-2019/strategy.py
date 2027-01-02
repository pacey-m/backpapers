"""Cryptocurrency 12-1-1 momentum (winner minus loser quintiles).

Paper: Grobys, K. and Sapkota, N. (2019), "Cryptocurrencies and momentum",
Economics Letters 180, 6-10. doi:10.1016/j.econlet.2019.03.028

Rules (meta.json "rules"):
1. Universe: the listed coins, chosen to match the paper's criterion of
   proof-of-work coins trading before 31 December 2014 (Stellar is included
   because the authors list it). The choice of these particular coins is ours,
   based on what has a price history.
2. Decide once a month, on the last UTC calendar day of the month. The new
   weights trade at the next session's close and are held for one month.
3. A coin is eligible on a decision date only if it has prices for the whole
   formation period: a month-end close twelve months before the current
   month-end, and one at the previous month-end. It also needs a current price
   on the decision date (our choice).
4. Signal for each eligible coin: the cumulative return over months t-12 to
   t-2, where t is the coming holding month. This is the close at the month-end
   one month before the decision date divided by the close at the month-end
   twelve months before the decision date, minus 1. The most recent month is
   skipped.
5. Sort the eligible coins by the signal in increasing order into five groups.
   The loser group (lowest signal) and the winner group (highest signal) each
   hold k = floor(N/5) coins, where N is the number of eligible coins (the
   rounding is our choice). If N is below 5, hold nothing (our choice).
6. Go long the winner group with equal weights summing to +100% of NAV, and
   short the loser group with equal weights summing to -100% of NAV. All other
   coins have zero weight.
7. At each month-end, re-sort and reset all weights. There are no stops,
   volatility scaling, trimming of extreme returns or other filters.

Implementation notes
* A month-end close is the coin's last observation on the last day of the
  calendar month or up to MAX_STALE_DAYS days before it. If there is none, the
  coin is ineligible. "Prices for the whole formation period" is read as the two
  month-end closes that rule 3 names.
* A coin with no price on the decision date (for example a series that has
  stopped) is ineligible.
* Ties in the signal are broken by ticker (alphabetical order).
* The engine's one forced initial decision is not a month-end. Its calendar
  month is treated as the current month, so the signal still uses completed
  month-ends only.
* lookback = 400 days covers the month-end twelve months back.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
GROUPS = 5
MAX_STALE_DAYS = 3


def _month_end_close(prices: pd.DataFrame, month: pd.Period) -> pd.Series:
    """Each coin's close at the end of ``month`` (NaN if there is no recent one)."""
    end = month.end_time.normalize()
    start = end - pd.Timedelta(days=MAX_STALE_DAYS)
    recent = prices.loc[(prices.index >= start) & (prices.index <= end)]
    if recent.empty:
        return pd.Series(np.nan, index=prices.columns)
    return recent.ffill().iloc[-1]


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "LTC-USD",
        "DOGE-USD",
        "XLM-USD",
        "XMR-USD",
        "DASH-USD",
        "DGB-USD",
        "NMC-USD",
        "PPC-USD",
        "BCN-USD",
        "VTC-USD",
        "MONA-USD",
        "SYS-USD",
        "XVG-USD",
        "RDD-USD",
        "FTC-USD",
    ]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = ctx.date.to_period("M")
        first = _month_end_close(prices, month - FORMATION_MONTHS)
        last = _month_end_close(prices, month - SKIP_MONTHS)
        current = prices.iloc[-1]

        eligible = (first > 0) & (last > 0) & (current > 0)
        signal = last[eligible] / first[eligible] - 1.0
        # Alphabetical first, then a stable sort, so ties are broken by ticker.
        ranked = signal.sort_index().sort_values(kind="mergesort")

        size = len(ranked) // GROUPS
        if size == 0:
            return {}

        losers = ranked.index[:size]
        winners = ranked.index[-size:]
        target = {ticker: 1.0 / size for ticker in winners}
        target.update({ticker: -1.0 / size for ticker in losers})
        return target
